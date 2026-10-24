from functools import lru_cache
import json
import secrets
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Cookie, Depends, Response, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from .config import ROOT, RUNTIME
from .data import DataRepository
from .storage import Store
from .schemas import SessionInput, StatusInput, GrantInput, AIInput, ChatInput
from .ai.client import AIUnavailable, protect_text
from .ai.rag import source_records
from .ai.service import AIService, facts_for

app = FastAPI(title="IQ12 2.0", docs_url="/api/docs", openapi_url="/api/openapi.json")

@lru_cache
def repository():
    return DataRepository()

@lru_cache
def store():
    return Store()

@lru_cache
def ai():
    return AIService(store())

@app.middleware("http")
async def origin_check(request: Request, call_next):
    origin = request.headers.get("origin")
    if request.method not in {"GET","HEAD","OPTIONS"} and origin and origin not in {"http://127.0.0.1:8000","http://localhost:8000","http://127.0.0.1:5173","http://localhost:5173"}:
        return JSONResponse({"detail":"Origin not permitted"},status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    return response

@app.exception_handler(AIUnavailable)
async def ai_error(request, exc):
    return JSONResponse({"detail":str(exc)},status_code=503)

def profile(iq12_session: str | None = Cookie(default=None)):
    if not iq12_session:
        raise HTTPException(401,"Select a manager profile")
    with store().db() as db:
        row = db.execute("SELECT profile FROM sessions WHERE token=?",(iq12_session,)).fetchone()
    if not row:
        raise HTTPException(401,"Session expired; select a manager profile")
    return row[0]

def ensure_team(team_id, person):
    ids = {t["team_id"] for t in repository().teams}
    if team_id not in ids and team_id!="all":
        raise HTTPException(404,"Unknown team")
    if person!="coordinator":
        with store().db() as db:
            row = db.execute("SELECT enabled FROM access_grants WHERE team_id=?",(person,)).fetchone()
        if team_id!=person or not row or not row[0]:
            raise HTTPException(403,"This manager has not been granted access to this team")

def finding(team_id,year,finding_id,person):
    ensure_team(team_id,person)
    if team_id=="all":
        raise HTTPException(400,"Select one team to explore detections")
    item = next((i for i in repository().analysis(team_id,year)["inventory"] if i["id"]==finding_id),None)
    if not item:
        raise HTTPException(404,"Finding not found for this team and year")
    return item

def public_finding(item):
    facts = facts_for(item)
    return {"id":item["id"],"type":item["type"],"questions":item["questions"],"edges":facts["relationships"],
            "scores":facts["scores"],"issue_id":item["issue_id"],"primary_representation":item["primary_representation"]}

def progress_payload(analysis,states):
    ids = {i["issue_id"] for i in analysis["inventory"]}
    done = {key for key,state in states.items() if state["addressed"]}
    by_question = {}
    for q in analysis["coverage"]:
        subset = {i["issue_id"] for i in analysis["inventory"] if q in i["questions"]}
        by_question[q] = {"total":len(subset),"done":len(subset&done),"qualified_findings":analysis["coverage"][q]}
    return {"total":len(ids),"done":len(ids&done),"questions":by_question}

@app.get("/api/health")
def health():
    return {"status":"ok","application":"IQ12 2.0"}

@app.post("/api/session")
def select_session(body:SessionInput,response:Response):
    # Local-only prototype profile selection; not a production identity provider.
    if body.profile!="coordinator" and body.profile not in {t["team_id"] for t in repository().teams}:
        raise HTTPException(404,"Unknown manager profile")
    if body.profile!="coordinator":
        ensure_team(body.profile,body.profile)
    token = secrets.token_urlsafe(32)
    with store().db() as db:
        db.execute("INSERT INTO sessions VALUES (?,?,?)",(token,body.profile,datetime.now(timezone.utc).isoformat()))
    response.set_cookie("iq12_session",token,httponly=True,samesite="strict",max_age=28800)
    return {"profile":body.profile}

@app.get("/api/bootstrap")
def bootstrap(person=Depends(profile)):
    repo = repository()
    teams = repo.teams if person=="coordinator" else [t for t in repo.teams if t["team_id"]==person]
    if person!="coordinator":
        ensure_team(person,person)
    return {"organization":"Willowmere Health","profile":person,"role":"Cross-team manager" if person=="coordinator" else "Team manager",
            "teams":teams,"years":list(range(2022,2027)),"questions":repo.question_metadata(),
            "knowledge_ready":(RUNTIME/"rag-chunks.json").is_file()}

@app.get("/api/scores")
def scores(team_id:str="all",year:int=Query(default=2026,ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    result = repository().score_summary(team_id,year)
    if person!="coordinator":
        result["team_scores"]=[t for t in result["team_scores"] if t["team_id"]==person]
        result.pop("organization_means",None)
    return result

@app.get("/api/analysis")
def analysis(team_id:str,year:int=Query(default=2026,ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    if team_id=="all":
        raise HTTPException(400,"Select an individual team")
    result = repository().analysis(team_id,year)
    states = store().statuses(team_id,year)
    return {"team_id":team_id,"year":year,"inventory":[public_finding(i) for i in result["inventory"]],
            "progress":progress_payload(result,states),"states":states,"correlations":result["correlations"],
            "benchmark_definition":result["benchmark_definition"]}

@app.get("/api/evidence")
def evidence(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    if person!="coordinator":
        raise HTTPException(403,"Internal evidence is restricted to the cross-team manager")
    item=finding(team_id,year,finding_id,person)
    run=repository().analysis(team_id,year)
    return {"finding":item,"active_alpha":run["alpha"],"coverage_shortfall":run["coverage_shortfall"],"ladder":run["ladder"],"benchmark_definition":run["benchmark_definition"]}

@app.post("/api/status")
def status(body:StatusInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    protect_text(body.feedback)
    store().update_status(item["issue_id"],team_id,year,body.addressed,body.feedback,person)
    return analysis(team_id,year,person)

@app.get("/api/activity")
def activity(person=Depends(profile)):
    allowed = [t["team_id"] for t in repository().teams] if person=="coordinator" else [person]
    for tid in allowed:
        ensure_team(tid,person)
    with store().db() as db:
        rows = [dict(r) for r in db.execute("SELECT * FROM issue_status ORDER BY updated_at DESC LIMIT 100") if r["team_id"] in allowed]
    return rows[:8]

@app.get("/api/access")
def grants(person=Depends(profile)):
    if person!="coordinator":
        raise HTTPException(403,"Only cross-team managers can manage access")
    with store().db() as db:
        enabled={r["team_id"]:bool(r["enabled"]) for r in db.execute("SELECT * FROM access_grants")}
    return [{**t,"enabled":enabled.get(t["team_id"],False)} for t in repository().teams]

@app.post("/api/access/{team_id}")
def grant(team_id:str,body:GrantInput,person=Depends(profile)):
    if person!="coordinator":
        raise HTTPException(403,"Only cross-team managers can manage access")
    ensure_team(team_id,person)
    if team_id=="all":
        raise HTTPException(400,"Grant access to individual teams")
    with store().db() as db:
        db.execute("INSERT OR REPLACE INTO access_grants VALUES (?,?)",(team_id,int(body.enabled)))
    return {"enabled":body.enabled}

@app.post("/api/ai/details")
def details(body:AIInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    feedback=store().statuses(team_id,year).get(item["issue_id"],{}).get("feedback","")
    return ai().generate(item,feedback,body.refresh)

@app.get("/api/ai/details/cached")
def cached_details(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    feedback=store().statuses(team_id,year).get(item["issue_id"],{}).get("feedback","")
    try:
        saved=ai().cached_details(item,feedback)
    except AIUnavailable:
        saved=None
    return {"available":saved is not None,"details":saved}

@app.get("/api/ai/history")
def history(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    finding(team_id,year,finding_id,person)
    return ai().history(team_id,year,finding_id)

@app.post("/api/ai/chat")
def chat(body:ChatInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not body.message.strip():
        raise HTTPException(422,"Enter a message")
    if body.question is not None and body.question not in item['questions']:
        raise HTTPException(400,"The selected question does not belong to this detection")
    item = {**item, 'selected_question': body.question or item['questions'][0],
            'team_name': next(t['team_name'] for t in repository().teams if t['team_id'] == team_id)}
    feedback=store().statuses(team_id,year).get(item["issue_id"],{}).get("feedback","")
    return ai().chat(item,feedback,body.message)

@app.post("/api/ai/score-notes")
def score_notes(body:AIInput,team_id:str,questions:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    from .config import QUESTIONS, HIERARCHY
    qs=questions.split(",")
    groups=[[q for q,h in zip(QUESTIONS,HIERARCHY) if h==group] for group in dict.fromkeys(HIERARCHY)] + [QUESTIONS]
    if qs not in groups:
        raise HTTPException(400,"Choose a documented question hierarchy group")
    summary=repository().score_summary(team_id,year)
    item={"id":f"{team_id}:{year}:Score Analysis:{'-'.join(qs)}","type":"Score Analysis", "team_id":team_id,"year":year,"questions":qs,"edges":[],
          "scores":{q:{"team_mean":summary["questions"][q]["mean"],"benchmark_mean":summary["questions"][q]["benchmark_mean"],"gap":summary["questions"][q]["gap"],"team_n":summary["respondents"],"benchmark_n":len(repository().benchmark_year(year))} for q in qs}}
    feedback="\n".join(s["feedback"] for s in store().statuses(team_id,year).values() if s["feedback"])
    return ai().generate(item,feedback[:8000],body.refresh)

@app.get("/api/sources/{source_id}")
def source(source_id:str,person=Depends(profile)):
    record=next((r for r in source_records() if r["id"]==source_id),None)
    if not record:
        raise HTTPException(404,"Unknown reference")
    return FileResponse(ROOT/record["path"],media_type="application/pdf")

# A built frontend can be served by the same local backend, avoiding CORS/secrets in JS.
dist=ROOT/"frontend/dist"
if dist.exists():
    app.mount("/",StaticFiles(directory=dist,html=True),name="frontend")

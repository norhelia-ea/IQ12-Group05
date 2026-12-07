from functools import lru_cache
import json
import os
import hashlib
import secrets
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Cookie, Depends, Response, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from .config import ROOT, RAG_DIR, allowed_origins, secure_cookies, SESSION_COOKIE, LOCAL_PROFILE, WILLOWMERE_DIR
from .data import DataRepository
from .storage import Store
from .schemas import SessionInput, StatusInput, FeedbackInput, NoteInput, GrantInput, AIInput, ChatInput, ReportInput, ReportDownloadInput
from .ai.client import AIUnavailable, AIBusy, AITransient, protect_text
from .ai.rag import source_records
from .ai.service import AIService, facts_for
from .ai.daily_tip import DailyTips

app = FastAPI(title="IQ12 2.0", docs_url="/api/docs", openapi_url="/api/openapi.json")

@lru_cache
def repository():
    try:
        return DataRepository()
    except (AssertionError, OSError, ValueError, KeyError):
        raise HTTPException(503,"The synthetic datasets are missing or failed validation. Restore the reviewed data files and restart the backend; no responses were imputed.") from None

@lru_cache
def store():
    return Store()

@lru_cache
def ai():
    return AIService(store())

@app.middleware("http")
async def origin_check(request: Request, call_next):
    origin = request.headers.get("origin")
    if request.method not in {"GET","HEAD","OPTIONS"} and origin and origin not in allowed_origins():
        return JSONResponse({"detail":"Origin not permitted"},status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    return response

@app.exception_handler(AIBusy)
async def ai_busy(request, exc):
    # Only local admission failures carry this code. Provider/rate-limit errors
    # retain the existing manual-retry path and are never auto-retried.
    return JSONResponse({"detail":str(exc),"code":"ai_busy"},status_code=409,
                        headers={"Retry-After":"2"})

@app.exception_handler(AITransient)
async def ai_transient(request, exc):
    return JSONResponse({"detail":str(exc),"code":"ai_transient"},status_code=503,
                        headers={"Retry-After":str(exc.retry_after)})

@app.exception_handler(AIUnavailable)
async def ai_error(request, exc):
    return JSONResponse({"detail":str(exc)},status_code=503)

def profile(iq12_session: str | None = Cookie(default=None,alias=SESSION_COOKIE)):
    if not iq12_session:
        raise HTTPException(401,"Select a manager profile")
    with store().db() as db:
        row = db.execute("SELECT profile FROM sessions WHERE token=?",(iq12_session,)).fetchone()
    if not row:
        raise HTTPException(401,"Session expired; select a manager profile")
    return row[0]

@lru_cache
def daily_tips():
    return DailyTips(store())

@app.post("/api/daily-tip")
def daily_tip(retry: bool = False, person=Depends(profile)):
    return daily_tips().get(retry=retry)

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
            "scores":facts["scores"], **{key:item[key] for key in ("issue_id", "primary_representation", "displayed", "suppression_reason", "represented_by_ids", "covered_by_displayed_relationship_ids", "counts_toward_progress", "progress_id")}}

def progress_payload(analysis,states):
    ids = {i["progress_id"] for i in analysis["inventory"] if i["counts_toward_progress"]}
    done = {key for key,state in states.items() if state["addressed"]}
    by_question = {}
    for q in analysis["coverage"]:
        subset = {i["progress_id"] for i in analysis["inventory"] if i["counts_toward_progress"] and q in i["questions"]}
        by_question[q] = {"total":len(subset),"done":len(subset&done),"qualified_findings":analysis["coverage"][q]}
    return {"total":len(ids),"done":len(ids&done),"questions":by_question}

@lru_cache
def dataset_fingerprints():
    return {"willowmere":hashlib.sha256((WILLOWMERE_DIR / "synthetic_engagement.csv").read_bytes()).hexdigest(),
            "benchmark":hashlib.sha256((ROOT / "data_generation/benchmark/outputs/synthetic_engagement.csv").read_bytes()).hexdigest()}

@app.get("/api/health")
def health():
    from .analytics import QUALIFICATION_POLICY
    return {"status":"ok","application":"IQ12 2.0","local_profile":LOCAL_PROFILE,
            "qualification_policy":QUALIFICATION_POLICY.model_dump(),
            "dataset_sha256":dataset_fingerprints(),
            "release_commit":os.environ.get("RENDER_GIT_COMMIT", "")}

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
    response.set_cookie(SESSION_COOKIE,token,httponly=True,samesite="strict",max_age=28800,secure=secure_cookies())
    return {"profile":body.profile}

@app.get("/api/bootstrap")
def bootstrap(person=Depends(profile)):
    repo = repository()
    teams = repo.teams if person=="coordinator" else [t for t in repo.teams if t["team_id"]==person]
    if person!="coordinator":
        ensure_team(person,person)
    return {"organization":"Willowmere Health","profile":person,"role":"Cross-team manager" if person=="coordinator" else "Team manager",
            "teams":teams,"years":list(range(2022,2027)),"questions":repo.question_metadata(),
            "knowledge_ready":(RAG_DIR/"rag-chunks.json").is_file()}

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
    states = store().detection_states(team_id,year)
    return {"team_id":team_id,"year":year,"inventory":[public_finding(i) for i in result["inventory"]],
            "progress":progress_payload(result,states),"states":states,"correlations":result["correlations"],
            "benchmark_definition":result["benchmark_definition"], "legacy_records":store().legacy_records(team_id,year)}

@app.get("/api/relationship-history")
def relationship_history(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    import numpy as np
    from .config import QUESTIONS
    from .analytics import correlation_matrix
    result=[]
    for wave in range(2022,2027):
        team=repository().selected(team_id,wave)
        benchmark=repository().benchmark_year(wave)
        team_r=correlation_matrix(team[QUESTIONS].to_numpy(dtype=float))
        benchmark_r=correlation_matrix(benchmark[QUESTIONS].to_numpy(dtype=float))
        edges=[]
        for edge in item['edges']:
            a,b=edge['a'],edge['b']
            rt=float(team_r[QUESTIONS.index(a),QUESTIONS.index(b)])
            rb=float(benchmark_r[QUESTIONS.index(a),QUESTIONS.index(b)])
            edges.append({'a':a,'b':b,'team_r':rt if np.isfinite(rt) else None,
                          'benchmark_r':rb if np.isfinite(rb) else None})
        historical=next((candidate for candidate in repository().analysis(team_id,wave)["inventory"]
                         if candidate["displayed"] and candidate["type"]==item["type"]
                         and candidate["questions"]==item["questions"]),None)
        result.append({'year':wave,'edges':edges,'present':historical is not None,
                       'finding_id':historical['id'] if historical else None})
    return {'team_id':team_id,'selected_year':year,'questions':item['questions'],
            'history':result,'description':'Years in which the same displayed detection type and question set is present.'}

@app.get("/api/coverage")
def coverage_report(person=Depends(profile)):
    if person!='coordinator':
        raise HTTPException(403,'Coverage reporting is restricted to the cross-team manager')
    from scripts.coverage_report import build_report
    return build_report(repository())

@app.get("/api/diagnostics")
def diagnostics(team_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    if person!='coordinator':
        raise HTTPException(403,'Internal diagnostics are restricted to the cross-team manager')
    if team_id=='all':
        raise HTTPException(400,'Select one team')
    from .analytics import candidates, prepare_fisher_evidence, QUALIFICATION_POLICY, qualifies
    candidates_,_,_=candidates(repository().selected(team_id,year),repository().benchmark_year(year),team_id,year)
    if getattr(QUALIFICATION_POLICY,"unique_adjustment",None)=="BH":
        prepare_fisher_evidence(candidates_)
        return {"active_alpha":.05,"diagnostic_only":True,"adjustment":"BH","family_size":78,
                "candidates":[{"id":i["id"],"type":i["type"],"questions":i["questions"],"raw_p_value":i["p_value"],
                               "bh_adjusted_p_value":i.get("bh_adjusted_p_value"),"qualifies_active":qualifies(i)}
                              for i in candidates_ if i["type"] in {"Score Difference","Unique Relationship"}]}
    # Sensitivity labels for Welch/Fisher candidates only. No selection, display or progress is changed.
    rows=[{'id':i['id'],'type':i['type'],'questions':i['questions'],'p_value':i['p_value'],
           'qualifies_at':{str(level):i['p_value']<=level for level in (.05,.10,.15,.20)}}
          for i in candidates_ if i['type'] in {'Score Difference','Unique Relationship'}]
    return {'active_alpha':.05,'diagnostic_only':True,'candidates':rows}

@app.get("/api/evidence")
def evidence(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    if person!="coordinator":
        raise HTTPException(403,"Internal evidence is restricted to the cross-team manager")
    item=finding(team_id,year,finding_id,person)
    run=repository().analysis(team_id,year)
    return {"finding":item,"active_alpha":run["alpha"],"coverage_shortfall":run["coverage_shortfall"],"ladder":run["ladder"],"benchmark_definition":run["benchmark_definition"],
            "qualification_policy":run["qualification_policy"],"zero_detection_questions":run["zero_detection_questions"]}

@app.post("/api/status")
def status(body:StatusInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not item["counts_toward_progress"]:
        raise HTTPException(409,"This finding has no independent progress item")
    if body.feedback is not None:
        protect_text(body.feedback)
    store().update_detection(item["id"],team_id,year,person,addressed=body.addressed,feedback=body.feedback)
    return analysis(team_id,year,person)

@app.post("/api/feedback")
def feedback(body:FeedbackInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not item["displayed"]:
        raise HTTPException(409,"This finding is preserved internally but is not displayed")
    protect_text(body.feedback)
    store().update_detection(item["id"],team_id,year,person,feedback=body.feedback)
    return analysis(team_id,year,person)

@app.get("/api/activity")
def activity(team_id:str|None=None,year:int|None=Query(default=None,ge=2022,le=2026),person=Depends(profile)):
    allowed = [t["team_id"] for t in repository().teams] if person=="coordinator" else [person]
    for tid in allowed:
        ensure_team(tid,person)
    if team_id is not None and team_id!="all":
        ensure_team(team_id,person)
        allowed=[team_id]
    with store().db() as db:
        rows = [dict(r) for r in db.execute("""SELECT finding_id AS issue_id,team_id,year,addressed,feedback,actor AS updated_by,created_at AS updated_at,kind,0 AS legacy FROM events_v2
            UNION ALL SELECT issue_id,team_id,year,addressed,feedback,updated_by,updated_at,'legacy',1 FROM issue_status
            ORDER BY updated_at DESC""") if r["team_id"] in allowed and (year is None or r["year"]==year)]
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
    if not item["displayed"]:
        raise HTTPException(409,"This finding is preserved internally but is not displayed")
    feedback,note_ids=store().note_context(team_id,year,item["id"])
    item={**item,"team_name":next(t['team_name'] for t in repository().teams if t['team_id']==team_id),
          "benchmark_label":repository().benchmark_label}
    result=ai().generate(item,feedback,body.refresh,note_ids=note_ids)
    if not result.get("cached"):
        store().record_activity(item["id"],team_id,year,"refresh" if body.refresh else "generation",person)
    return result

@app.get("/api/ai/details/cached")
def cached_details(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    feedback,note_ids=store().note_context(team_id,year,item["id"])
    try:
        saved=ai().cached_details(item,feedback,note_ids=note_ids)
    except AIUnavailable:
        saved=None
    # A generations-cache payload can outlive its immutable snapshot after a
    # runtime database reset. Never hand a stale snapshot identifier back to
    # the browser: it would make the next chat request fail even though chat
    # can safely continue from the finding itself.
    if saved is not None:
        saved_id=saved.get("snapshot_id")
        if not saved_id or store().snapshot(team_id,year,item["id"],str(saved_id)) is None:
            saved=None
    previous=store().snapshot(team_id,year,item["id"])
    previous_details=previous["details"] if previous else None
    if saved is None and previous_details is None:
        # Keep a compatible pre-notes v2 cache visible during upgrade/failure.
        # It is a previous output, never an invented historical snapshot.
        old_feedback=store().detection_states(team_id,year).get(item["id"],{}).get("feedback","")
        try:
            previous_details=ai().cached_details(item,old_feedback,prompt_version="2")
            if previous_details is not None:
                previous_details={key:value for key,value in previous_details.items()
                                  if key not in {"snapshot_id","finding_id"}}
        except AIUnavailable:
            pass
    return {"available":saved is not None,"details":saved,"previous_details":previous_details}

@app.get("/api/notes")
def notes(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    previous=store().detection_states(team_id,year).get(item["id"],{})
    return {"notes":store().notes(team_id,year,item["id"]),"preserved_feedback":previous if previous.get("feedback") else None}

@app.get("/api/notes/contained-pairs")
def contained_pair_history(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if item["type"] != "Unique Relationship" or len(item["questions"]) != 3 or not item["displayed"]:
        raise HTTPException(400,"Select a displayed three-question Unique Relationship")
    pairs=[i for i in repository().analysis(team_id,year)["inventory"]
           if i["type"]=="Unique Relationship" and len(i["questions"])==2
           and finding_id in i["represented_by_ids"]]
    return {"pairs":[{"id":pair["id"],"questions":pair["questions"],
                       **store().preserved_pair_history(team_id,year,pair["id"])} for pair in pairs]}

@app.post("/api/notes")
def save_note(body:NoteInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not item["displayed"]:
        raise HTTPException(409,"This finding is preserved internally but is not displayed")
    if not body.text.strip():
        raise HTTPException(422,"Enter a note before saving")
    protect_text(body.text)
    try:
        store().append_note(team_id,year,finding_id,str(body.note_id),body.text,person)
    except ValueError:
        raise HTTPException(409,"Note identifier is already in use") from None
    return notes(team_id,finding_id,year,person)

@app.delete("/api/notes/{note_id}")
def delete_note(note_id:str,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not item["displayed"]:
        raise HTTPException(409,"This finding is preserved internally but is not displayed")
    if not store().delete_note(team_id,year,finding_id,note_id):
        raise HTTPException(404,"Saved Note not found for this finding")
    return notes(team_id,finding_id,year,person)

@app.get("/api/ai/snapshots/{snapshot_id}")
def snapshot(snapshot_id:str,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    finding(team_id,year,finding_id,person)
    saved=store().snapshot(team_id,year,finding_id,snapshot_id)
    if not saved:
        saved=store().snapshot(team_id,year,finding_id)
        if not saved:
            raise HTTPException(404,"No saved AI details are available for this finding")
        saved={**saved,"context_notice":"That earlier version of the details is no longer available; showing the latest."}
    else:
        saved={**saved,"context_notice":None}
    return saved

@app.get("/api/ai/history")
def history(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    finding(team_id,year,finding_id,person)
    return ai().history(team_id,year,finding_id)

@app.delete("/api/ai/history")
def clear_chat_history(team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    finding(team_id,year,finding_id,person)
    return {"cleared":store().clear_history(team_id,year,finding_id)}

@app.post("/api/ai/chat")
def chat(body:ChatInput,team_id:str,finding_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    item=finding(team_id,year,finding_id,person)
    if not body.message.strip():
        raise HTTPException(422,"Enter a message")
    selected_question=body.question if body.question in item['questions'] else item['questions'][0]
    item = {**item, 'selected_question': selected_question,
            'team_name': next(t['team_name'] for t in repository().teams if t['team_id'] == team_id)}
    context_notice=None
    if body.snapshot_id is not None:
        displayed=store().snapshot(team_id,year,item['id'],str(body.snapshot_id))
        if displayed is None:
            displayed=store().snapshot(team_id,year,item['id'])
            if displayed is None:
                context_notice="The detection details on screen were out of date, so IQ12 answered using the current statistical finding without saved details."
            else:
                context_notice="The detection details on screen were out of date, so IQ12 answered using the latest saved details for this finding."
        if displayed is not None:
            item['displayed_ai']={"snapshot_id":displayed["snapshot_id"],"note_ids":displayed["note_ids"],
                                  "details":displayed["details"]}
    feedback,_=store().note_context(team_id,year,item["id"])
    result=ai().chat(item,feedback,body.message)
    store().record_activity(item["id"],team_id,year,"chat",person)
    return {**result,"context_notice":context_notice}

@app.post("/api/ai/score-notes")
def score_notes(body:AIInput,team_id:str,questions:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    from .config import QUESTIONS, HIERARCHY
    qs=questions.split(",")
    groups=[[q for q,h in zip(QUESTIONS,HIERARCHY) if h==group] for group in dict.fromkeys(HIERARCHY)] + [QUESTIONS]
    if qs not in groups:
        raise HTTPException(400,"Choose a documented question hierarchy group")
    summary=repository().score_summary(team_id,year)
    item={"id":f"{team_id}:{year}:Score Analysis:{'-'.join(qs)}","type":"Score Analysis", "team_id":team_id,"team_name":"All teams" if team_id=="all" else next(t['team_name'] for t in repository().teams if t['team_id']==team_id),"year":year,"questions":qs,"edges":[],
          "scores":{q:{"team_mean":summary["questions"][q]["mean"],"benchmark_mean":summary["questions"][q]["benchmark_mean"],"gap":summary["questions"][q]["gap"],"team_n":summary["respondents"],"benchmark_n":len(repository().benchmark_year(year))} for q in qs}}
    item['team_names']={t['team_id']:t['team_name'] for t in repository().teams if team_id=='all' or t['team_id']==team_id}
    feedback=store().team_note_context(team_id,year)
    return ai().generate(item,feedback,body.refresh)

@lru_cache
def reports():
    from .ai.reports import ReportService
    return ReportService()

@app.post("/api/ai/report")
def engagement_report(body:ReportInput,team_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    from .reporting import build_report_context
    context,figures=build_report_context(repository(),store(),team_id,year,body,progress_payload,
        technical=person=='coordinator' and body.audience.value=='myself')
    # Report generation is read-only: no activity, notes, snapshots or status writes.
    return reports().generate(context,figures)

@app.post('/api/ai/report/docx')
def engagement_report_docx(body:ReportDownloadInput,team_id:str,year:int=Query(ge=2022,le=2026),person=Depends(profile)):
    ensure_team(team_id,person)
    from .report_docx import make_docx, make_organization_docx
    document=reports().cached_document(body.report_id,team_id,year)
    if document['scope']['organization_wide']:
        filename=f'Willowmere_Health_Organization_Engagement_Report_{year}.docx'
        content=make_organization_docx(document)
    else:
        team=document['scope']['team_name'].replace(' ','_').replace('&','and')
        filename=f'{team}_Team_Engagement_Report_{year}.docx'
        content=make_docx(document)
    return Response(content=content,media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    headers={'Content-Disposition':f'attachment; filename="{filename}"','Cache-Control':'no-store'})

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

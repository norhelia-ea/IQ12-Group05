import React, { useEffect, useLayoutEffect, useRef, useState, useId } from "react";
import { createRoot } from "react-dom/client";
import { createPortal } from "react-dom";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  ChartNoAxesCombined,
  Check,
  ChevronDown,
  CircleHelp,
  ClipboardCheck,
  Home,
  History,
  LoaderCircle,
  MessageCircle,
  RefreshCw,
  Send,
  Settings2,
  ShieldCheck,
  Sparkles,
  Trash2,
  UsersRound,
  UserRound,
  UserRoundX,
  X,
} from "lucide-react";
import { api, params, APIError } from "./api";
import type {
  Analysis,
  Bootstrap,
  Citation,
  Details,
  Finding,
  Message,
  ScoreSummary,
  Team,
  SavedNote,
} from "./types";
import {
  format,
  Gap,
  Gauge,
  Logo,
  Network,
  percentage,
  Sources,
  Trend,
  TypeBadge,
  typeDescriptions,
  detectionDescription,
} from "./components";
import "./style.css";
import { DetectionHeatmap, TeamScoreHeatmap } from "./TeamScoreHeatmap";
import {
  ordinal,
  displayedRelationships,
  hierarchyPalette,
  technicalFormat,
  scoreColor,
  scoreTone,
  hierarchyLabel,
  teamColor,
} from "./presentation";
import { useDetectionAI } from "./useDetectionAI";

import {CalculationHelp, ScoreNotesCard, RelationshipHistory} from "./CompletionPanels";
import {useScoreNotes} from "./useScoreNotes";

import { ReportLauncher } from "./Report";
import { DailyTip, useDailyTip } from "./DailyTip";

type Page = "Home" | "Score Analysis" | "Engagement Progress";
type RecentDetection = {teamId:string;year:number;findingId:string;question:string;type:string;questions:string[]};
type ChatIssue = {
  message: string;
  retry: boolean;
  kind: "busy" | "session" | "network" | "unavailable" | "stale" | "other";
};

function dynamicsPrompt(finding: Finding): string {
  if (finding.type === "Connected Weakness")
    return "What are some common themes, scenarios, or other factors that could be contributing to these lower scores all being connected?";
  if (finding.type === "Connected Strength")
    return "What are some common themes, scenarios, or other factors that could be contributing to these higher scores all being connected?";
  if (finding.type === "Unique Relationship") {
    const below = finding.edges.every(edge => edge.team_r < edge.benchmark_r);
    const above = finding.edges.every(edge => edge.team_r > edge.benchmark_r);
    if (below || above)
      return `Why might employees in this team be ${below ? "less" : "more"} likely to have similar scores between the questions involved relative to the benchmark?`;
  }
  return "What possible experiences could help us understand this finding without assuming a cause?";
}

export function describeChatError(error: unknown): ChatIssue {
  if (!(error instanceof APIError)) {
    return {message:"IQ12 couldn't reach the server. Check your connection and try again.",retry:true,kind:"network"};
  }
  const text=error.message.toLowerCase();
  if (error.status===401) return {message:"Your session ended. Select your manager profile again to continue.",retry:false,kind:"session"};
  if (error.code==="ai_busy" || error.status===409 && text.includes("request")) return {message:"IQ12 is busy finishing another request. Try again in a moment.",retry:true,kind:"busy"};
  if (error.status===404 || error.status===409 && (text.includes("finding") || text.includes("shown"))) return {message:"This finding is no longer shown for the selected team and year. Choose another pattern.",retry:false,kind:"stale"};
  if (error.status===502 || error.status===504) return {message:"IQ12 couldn't reach the server. Check your connection and try again.",retry:true,kind:"network"};
  if (error.status===503 && /credential|api key|authentication|assistant isn't available/.test(text)) return {message:"The AI assistant isn't available right now. Statistics and saved notes still work.",retry:false,kind:"unavailable"};
  if (error.status===503) return {message:"IQ12 couldn't produce a reliable answer this time. Your message is still in the box, try again.",retry:true,kind:"unavailable"};
  return {message:"IQ12 couldn't complete that message. Your text is still in the box, so you can try again.",retry:true,kind:"other"};
}
function App() {
  const [compactNavigation,setCompactNavigation]=useState(()=>window.matchMedia('(max-width: 900px)').matches);
  useEffect(()=>{
    const media=window.matchMedia('(max-width: 900px)');
    const update=()=>setCompactNavigation(media.matches);
    media.addEventListener('change',update);
    return()=>media.removeEventListener('change',update);
  },[]);
  const [boot, setBoot] = useState<Bootstrap | null>(null),
    [page, setPage] = useState<Page>("Engagement Progress");
  const [team, setTeam] = useState("WH-O01-T01"),
    [year, setYear] = useState(2026),
    [question, setQuestion] = useState("Q00"),
    [pattern, setPattern] = useState(-1);
  const [scores, setScores] = useState<ScoreSummary | null>(null),
    [analysis, setAnalysis] = useState<Analysis | null>(null),
    [loading, setLoading] = useState(true),
    [error, setError] = useState("");
  const [busy, setBusy] = useState(false),
    [saving, setSaving] = useState(false);
  const [lookback,setLookback]=useState<number|null>(null);
  const [homeResultView,setHomeResultView]=useState<"detections"|"scores">("detections");
  const scoreVisited=useRef(false);
  const [notePreview, setNotePreview] = useState<SavedNote | null>(null);
  const [messages, setMessages] = useState<Message[]>([]),
    [message, setMessage] = useState("");
  const [chatError,setChatError]=useState<ChatIssue|null>(null);
  const [chatNotice,setChatNotice]=useState("");
  const [chatRetryText,setChatRetryText]=useState("");
  const chatAlertRef=useRef<HTMLDivElement>(null);
  const chatHistoryRef=useRef<HTMLDivElement>(null);
  const newChatAnswerRef=useRef(false);
  const chatInputRef=useRef<HTMLTextAreaElement>(null);
  const followLatestRef=useRef(true);
  const [chatExpanded,setChatExpanded]=useState(true);
  const [clearingChat,setClearingChat]=useState(false);
  const chatMutationRef=useRef(0);
  const [notesExpanded,setNotesExpanded]=useState(true);
  const [evidence, setEvidence] = useState<any>(null),
    [questionModal, setQuestionModal] = useState(""),
    [access, setAccess] = useState<Team[] | null>(null);
  const [resumeTarget, setResumeTarget] = useState<{
    team: string; year: number; question: string; findingId: string;
  } | null>(null);
  const [overview, setOverview] = useState<
      { team: Team; analysis: Analysis }[]
    >([]);
  const [recentFindings,setRecentFindings]=useState<RecentDetection[]>([]);
  const {values: scoreNotes, status: scoreNoteStatus, generate: generateScoreNotes, forTeam: scoreNotesForTeam, statusForTeam: scoreNoteStatusForTeam} = useScoreNotes({
    enabled: Boolean(boot) && page === "Score Analysis" && !loading && scores?.team_id === team && scores?.year === year,
    profile: boot?.profile ?? "", team, year, questions: boot?.questions ?? [],
  });
  async function loadProfile(profile?: string) {
    try {
      setError("");
      if (profile) await api("/session", { profile });
      let data: Bootstrap;
      try {
        data = await api("/bootstrap");
      } catch {
        await api("/session", { profile: "coordinator" });
        data = await api("/bootstrap");
      }
      scoreVisited.current=page==="Score Analysis";
      setBoot(data);
      setTeam(page==="Score Analysis" && data.profile==="coordinator" ? "all" : data.teams[0].team_id);
    } catch (e) {
      setError((e as Error).message);
      setLoading(false);
    }
  }
  useEffect(() => {
    loadProfile();
  }, []);
  useEffect(() => {
    if (!boot) return;
    let live = true;
    setLoading(true);
    setError("");
    setPattern(-1);
    Promise.all([
      api<ScoreSummary>("/scores?" + params(team, year)),
      team === "all"
        ? Promise.resolve(null)
        : api<Analysis>("/analysis?" + params(team, year)),
    ])
      .then(([s, a]) => {
        if (live) {
          setScores(s);
          setAnalysis(a);
          setLoading(false);
        }
      })
      .catch((e) => {
        if (live) {
          setError(e.message);
          setLoading(false);
        }
      });
    return () => {
      live = false;
    };
  }, [boot, team, year]);
  useEffect(() => {
    if (!boot || page !== "Home") return;
    let live = true;
    setOverview([]);
    Promise.all(
      boot.teams.map(async (t) => ({
        team: t,
        analysis: await api<Analysis>("/analysis?" + params(t.team_id, year)),
      })),
    )
      .then((x) => {
        if (live) setOverview(x);
      })
      .catch((e) => { if (live) setError(e.message); });
    return () => {
      live = false;
    };
  }, [boot, page, team, year]);
  const dailyTip = useDailyTip(Boolean(boot));
  const currentOverview = overview.filter(x => x.analysis.year === year && (team === "all" || x.team.team_id === team));
  const homeRelationships = displayedRelationships(currentOverview.flatMap(x => x.analysis.inventory));
  const questionRelationships = displayedRelationships(analysis?.inventory ?? []);
  const meta = boot?.questions.find((q) => q.id === question);
  const relevant =
    analysis?.team_id === team && analysis.year === year
      ? analysis.inventory.filter(
          (i) => i.displayed && i.questions.includes(question),
        )
      : [];
  const relationshipPatterns = relevant.filter(
    (i) => i.type !== "Score Difference",
  );
  const scoreFinding = relevant.find((i) => i.type === "Score Difference");
  const selectedQuestionIndex=boot?.questions.findIndex(item=>item.id===question) ?? -1;
  const nextQuestion=boot && selectedQuestionIndex>=0 ? boot.questions[selectedQuestionIndex+1]?.id : undefined;
  const active: Finding | undefined =
    pattern < 0 ? scoreFinding : relationshipPatterns[pattern];
  useEffect(()=>{
    if(!boot)return;
    try {
      const saved=JSON.parse(localStorage.getItem(`iq12-recent-detections:${boot.profile}`)??'[]');
      setRecentFindings(Array.isArray(saved)?saved.filter(row=>row && typeof row.findingId==='string').slice(0,3):[]);
    } catch {setRecentFindings([]);}
  },[boot?.profile]);
  useEffect(()=>{
    if(!boot || page!=="Engagement Progress" || !active?.displayed || loading)return;
    const visit:RecentDetection={teamId:team,year,findingId:active.id,question,type:active.type,questions:active.questions};
    setRecentFindings(previous=>{
      if(previous[0]?.findingId===visit.findingId)return previous;
      const next=[visit,...previous.filter(row=>row.findingId!==visit.findingId)].slice(0,3);
      localStorage.setItem(`iq12-recent-detections:${boot.profile}`,JSON.stringify(next));
      return next;
    });
  },[boot?.profile,page,active?.id,team,year,question,loading]);
  useEffect(() => {
    if (!resumeTarget || loading || !analysis || analysis.team_id !== resumeTarget.team ||
        analysis.year !== resumeTarget.year || team !== resumeTarget.team ||
        year !== resumeTarget.year || question !== resumeTarget.question) return;
    const finding = analysis.inventory.find((i) => i.id === resumeTarget.findingId && i.displayed);
    if (finding) {
      const patterns = analysis.inventory.filter((i) => i.displayed &&
        i.type !== "Score Difference" && i.questions.includes(question));
      setPattern(finding.type === "Score Difference" ? -1 : patterns.findIndex((i) => i.id === finding.id));
    } else {
      setError("This historical finding is preserved but is not displayed under the current rules. Its completion has not been reassigned.");
    }
    setResumeTarget(null);
  }, [resumeTarget, analysis, loading, team, year, question]);
  const chatScope = useRef("");
  chatScope.current = `${team}:${year}:${question}:${active?.id ?? ""}`;
  const notesAI = useDetectionAI(
    team,
    year,
    page === "Engagement Progress" ? active?.id : undefined,
  );
  const generated = notesAI.displayed;
  const state = active ? analysis?.states[active.id] : undefined;
  const addressed = Boolean(active?.counts_toward_progress && state?.addressed);
  const qp = analysis?.progress.questions[question];
  const pct = analysis
    ? percentage(analysis.progress.done, analysis.progress.total)
    : 0;
  const teamName =
    team === "all"
      ? "All teams"
      : (boot?.teams.find((t) => t.team_id === team)?.team_name ?? "");
  useEffect(() => {
    const revision=chatMutationRef.current;
    setMessages([]);
    setMessage("");
    setChatError(null);
    setChatNotice("");
    setChatRetryText("");
    newChatAnswerRef.current=false;
    followLatestRef.current=true;
    if (!active) return;
    let live = true;
    api<Message[]>("/ai/history?" + params(team, year, active.id))
      .then((data) => {
        if (live && revision===chatMutationRef.current) setMessages(data);
      })
      .catch((e) => {
        if (live) setChatError(describeChatError(e));
      });
    return () => {
      live = false;
    };
  }, [active?.id, team, year]);
  useLayoutEffect(() => {
    const history=chatHistoryRef.current;
    if (!chatExpanded || !history) return;
    if (newChatAnswerRef.current) {
      const answer=history.querySelector<HTMLElement>('.chat-message.assistant:last-child');
      if (answer) history.scrollTop += answer.getBoundingClientRect().top-history.getBoundingClientRect().top;
      newChatAnswerRef.current=false;
    } else if (followLatestRef.current) history.scrollTop=history.scrollHeight;
  },[messages,chatExpanded]);
  useEffect(()=>{
    setChatError(null);
    setChatNotice("");
    setChatRetryText("");
  },[team,year,question,active?.id]);
  useEffect(() => {
    setNotePreview(null);
  }, [active?.id]);
  async function generate(refresh = false) {
    if (!busy) await notesAI.generate(refresh);
  }
  async function saveStatus(done: boolean) {
    if (!active || saving || !active.counts_toward_progress) return;
    const requestScope = chatScope.current;
    setSaving(true);
    setError("");
    try {
      const result = await api<Analysis>(
        "/status?" + params(team, year, active.id),
        { addressed: done },
      );
      if (chatScope.current.startsWith(`${team}:${year}:`)) setAnalysis(result);
    } catch (e) {
      if (chatScope.current === requestScope) setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }
  async function send(explicitText?:string, allowBusyRetry=true) {
    const draft=explicitText ?? message;
    if (!active || !draft.trim() || busy) return;
    setBusy(true);
    setChatError(null);
    const text = draft;
    setChatRetryText(text);
    const requestScope = chatScope.current;
    const activeQuestion=active.questions.includes(question) ? question : active.questions[0];
    try {
      const request=()=>api<{ answer: string; citations: Citation[]; context_notice?:string|null }>(
        "/ai/chat?" + params(team, year, active.id),
        { message: text, question:activeQuestion, ...(generated?.snapshot_id ? { snapshot_id: generated.snapshot_id } : {}) },
      );
      let result;
      try { result=await request(); }
      catch(e) {
        if (allowBusyRetry && e instanceof APIError && e.code==="ai_busy") {
          await new Promise(resolve=>window.setTimeout(resolve,e.retryAfter*1000));
          if (chatScope.current!==requestScope) return;
          result=await request();
        } else throw e;
      }
      if (chatScope.current !== requestScope) return;
      // Respect a manager who scrolled up to read earlier messages. Only
      // follow the new answer when the chat was already at its latest turn.
      newChatAnswerRef.current=followLatestRef.current;
      setMessages((p) => [
        ...p,
        { role: "user", content: text },
        {
          role: "assistant",
          content: result.answer,
          citations: result.citations,
        },
      ]);
      setMessage((draft) => (draft === text ? "" : draft));
      setChatError(null);
      setChatRetryText("");
      if (result.context_notice) {
        setChatNotice(result.context_notice);
        void notesAI.reload();
      }
    } catch (e) {
      if (chatScope.current === requestScope) setChatError(describeChatError(e));
    } finally {
      setBusy(false);
    }
  }
  async function clearChat() {
    if (!active || !messages.length || busy || clearingChat) return;
    if (!window.confirm("Clear this conversation? Its messages and citations will be permanently deleted.")) return;
    const requestScope=chatScope.current;
    setClearingChat(true);
    setChatError(null);
    try {
      await api<{cleared:number}>("/ai/history?"+params(team,year,active.id),undefined,"DELETE");
      if (chatScope.current!==requestScope) return;
      chatMutationRef.current+=1;
      setMessages([]);
      setMessage("");
      setChatNotice("");
      setChatRetryText("");
      followLatestRef.current=true;
    } catch(e) {
      if (chatScope.current===requestScope) setChatError(
        e instanceof APIError && e.status===401
          ? describeChatError(e)
          : {message:"Could not clear this conversation. Its messages are still available; please try again.",retry:false,kind:"other"},
      );
    } finally {
      setClearingChat(false);
    }
  }
  function fillChatPrompt(text:string) {
    setMessage(text);
    chatInputRef.current?.focus();
  }
  useEffect(()=>{
    if(chatExpanded && (chatError || chatNotice)) chatAlertRef.current?.scrollIntoView({behavior:"smooth",block:"nearest"});
  },[chatError,chatNotice,chatExpanded]);
  async function openEvidence() {
    if (!active) return;
    try {
      const [details,diagnostics]=await Promise.all([api<any>("/evidence?"+params(team,year,active.id)),api<any>("/diagnostics?"+params(team,year))]);
      setEvidence({...details,diagnostics});
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function openAccess() {
    try {
      setAccess(await api<Team[]>("/access"));
    } catch (e) {
      setError((e as Error).message);
    }
  }
  function goProgress(id: string) {
    setResumeTarget(null);
    setTeam(id);
    setPage("Engagement Progress");
    setQuestion("Q00");
    setPattern(-1);
  }
  function resumeFinding(id: string, selectedYear: number, findingId: string, selectedQuestion: string) {
    goProgress(id);
    setYear(selectedYear);
    setQuestion(selectedQuestion);
    setResumeTarget({ team: id, year: selectedYear, question: selectedQuestion, findingId });
  }
  const comparisonYear = lookback !== null && lookback < year ? lookback : year > 2022 ? year - 1 : null;
  const previousWave = scores?.history.find(h=>h.year===comparisonYear);
  const previous = previousWave?.overall;
  const performanceTeam =
    scores?.team_scores.find((t) => t.team_id === team) ??
    scores?.team_scores[0];
  const performanceNote = performanceTeam
    ? scoreNotesForTeam(performanceTeam.team_id, "Team Performance")
    : undefined;
  const performanceNoteStatus = performanceTeam
    ? scoreNoteStatusForTeam(performanceTeam.team_id, "Team Performance")
    : undefined;
  useEffect(() => {
    if (boot && page === "Score Analysis" && !loading &&
        scores?.team_id === team && scores?.year === year && performanceTeam) {
      void generateScoreNotes("Team Performance", false, performanceTeam.team_id);
    }
  }, [boot, page, loading, scores?.team_id, scores?.year, team, year,
      performanceTeam?.team_id, generateScoreNotes]);
  const questionOrder = [
    ...Array.from(
      { length: 12 },
      (_, i) => `Q${String(i + 1).padStart(2, "0")}`,
    ),
    "Q00",
  ];
  const upNext = questionOrder
    .flatMap((q) =>
      currentOverview.flatMap(({ team: t, analysis: a }) => {
        const next = a.inventory.find(
          (i) =>
            i.questions.includes(q) &&
            i.counts_toward_progress &&
            !a.states[i.id]?.addressed,
        );
        return next ? [{ team: t, finding: next, question: q }] : [];
      }),
    )
    .filter(
      (x, i, all) => all.findIndex((v) => v.finding.id === x.finding.id) === i,
    )
    .slice(0, 3);
  const lastDetections = recentFindings.filter(entry=>boot?.teams.some(item=>item.team_id===entry.teamId));
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Logo />
        <div className="workspace-name">
          <span className="org-monogram">W</span>
          <div>
            Willowmere Health<small>Manager workspace</small>
          </div>
        </div>
        <div className="nav-label">YOUR WORKSPACE</div>
        <nav>
          {(["Home", "Engagement Progress", "Score Analysis"] as Page[]).map(
            (p, i) => {
              const Icon = [Home, Activity, ChartNoAxesCombined][i];
              return (
                <button
                  key={p}
                  className={page === p ? "nav-item active" : "nav-item"}
                  aria-label={p}
                  onClick={() => {
                    setPage(p);
                    if(p==="Score Analysis" && !scoreVisited.current) {
                      scoreVisited.current=true;
                      if(boot?.profile==="coordinator")setTeam("all");
                    }
                  }}
                >
                  <Icon size={18} />
                  <span className="nav-item-label">{p}</span>
                  {page === p && <span className="nav-dot" aria-hidden="true" />}
                </button>
              );
            },
          )}
        </nav>
        <div className="sidebar-guide"><DailyTip state={dailyTip} /></div>
        <div className="sidebar-bottom">
          {boot?.profile === "coordinator" && (
            <button className="nav-item" onClick={openAccess}>
              <ShieldCheck size={17} />
              Team access
            </button>
          )}
          <div className="profile">
            <div className="avatar">
              {boot?.profile === "coordinator" ? "CM" : "TM"}
            </div>
            <div>
              <strong>
                {boot?.profile === "coordinator"
                  ? "Cross-team manager"
                  : "Team manager"}
              </strong>
              <small>Willowmere Health</small>
            </div>
          </div>
          {!compactNavigation && (<label className="profile-switch">
            <span>Manager view</span>
            <select
              aria-label="Manager view"
              value={boot?.profile ?? "coordinator"}
              onChange={(e) => loadProfile(e.target.value)}
            >
              <option value="coordinator">Cross-team manager</option>
              {(boot?.profile === "coordinator"
                ? boot.teams
                : (boot?.teams ?? [])
              ).map((t) => (
                <option key={t.team_id} value={t.team_id}>
                  {t.team_name} manager
                </option>
              ))}
            </select>
          </label>) }
        </div>
      </aside>
      <div className="main-shell">
        <header className="topbar">
          <div className="breadcrumbs">
            Workspace <span>/</span> <strong>{page}</strong>
          </div>
          <div className="topbar-right">
            <span className="live-dot" />
            Annual engagement survey
            <span className="topbar-divider" />
            <span>{year} survey</span>
            <CircleHelp size={17} />
          </div>
          {compactNavigation && <div className="mobile-manager-view"><label className="profile-switch">
            <span>Manager view</span>
            <select
              aria-label="Manager view"
              value={boot?.profile ?? "coordinator"}
              onChange={(e) => loadProfile(e.target.value)}
            >
              <option value="coordinator">Cross-team manager</option>
              {(boot?.profile === "coordinator"
                ? boot.teams
                : (boot?.teams ?? [])
              ).map((t) => (
                <option key={t.team_id} value={t.team_id}>
                  {t.team_name} manager
                </option>
              ))}
            </select>
          </label></div>}
        </header>
        <main>
          <div className="mobile-daily-tip"><DailyTip state={dailyTip} /></div>
          <div className="page-heading">
            <div>
              <div className="eyebrow">Connect. Understand. Improve.</div>
              <h1>{page}</h1>
              <p>
                {page === "Engagement Progress"
                  ? "Turn your team’s engagement patterns into meaningful conversations."
                  : page === "Score Analysis"
                    ? "A clearer picture of your employee experience."
                    : <>Welcome back! Continue where you left off, make progress on a different team, or look at topline results with IQ<sup>12</sup>.</>}
              </p>
            </div>
            <div className="filters">
              {page==="Engagement Progress" && boot && <ReportLauncher key={`${team}:${year}`} team={team} teamName={teamName} year={year}/>}
              {page==="Score Analysis" && <label>Lookback<div className="select-wrap"><select aria-label="Lookback" value={comparisonYear??"none"} disabled={year===2022} onChange={e=>setLookback(Number(e.target.value))}>{year===2022?<option value="none">No earlier wave</option>:boot?.years.filter(y=>y<year).map(y=><option key={y} value={y}>{y}</option>)}</select></div></label>}
              <label>
                Team
                <div className="select-wrap">
                  <select
                    aria-label="Team"
                    value={team}
                    onChange={(e) => setTeam(e.target.value)}
                  >
                    {boot?.profile === "coordinator" && (
                        <option value="all">All teams</option>
                      )}
                    {boot?.teams.map((t) => (
                      <option key={t.team_id} value={t.team_id}>
                        {t.team_name}
                      </option>
                    ))}
                  </select>
                  <ChevronDown size={14} />
                </div>
              </label>
              <label>
                Survey year
                <div className="select-wrap">
                  <select
                    aria-label="Survey year"
                    value={year}
                    onChange={(e) => setYear(Number(e.target.value))}
                  >
                    {boot?.years
                      .slice()
                      .reverse()
                      .map((y) => (
                        <option key={y}>{y}</option>
                      ))}
                  </select>
                  <ChevronDown size={14} />
                </div>
              </label>
            </div>
          </div>
          {error && (
            <div className="error-banner" role="alert">
              <CircleHelp size={18} />
              <span>{error}</span>
              <button aria-label="Dismiss error" onClick={() => setError("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {loading || !boot || !scores ? (
            <div className="loading">
              <LoaderCircle className="spin" />
              Preparing your engagement results…
            </div>
          ) : (
            <>
              {page === "Engagement Progress" && team === "all" && <section className="panel organization-report-summary"><h2>Organization-wide engagement</h2><p>Willowmere Health · {year} · {format(scores.overall)} / 5 overall engagement (Q01–Q12)</p><p>Use Report to summarize organization-wide scores, question-level trends, recorded team progress and recent activity. Select an individual team to explore its detections.</p><p>Recorded findings addressed reflects manager activity; it does not prove survey improvement.</p></section>}
              {page === "Engagement Progress" && analysis && (
                <>
                  <section className="progress-panel">
                    <div className="progress-icon">
                      <ClipboardCheck size={22} />
                    </div>
                    <div className="progress-copy">
                      <div className="section-overline">
                        OVERALL TEAM PROGRESS
                      </div>
                      <h3>
                        {analysis.progress.done}{" "}
                        <span>
                          of {analysis.progress.total} distinct issues addressed
                        </span>
                      </h3>
                      <div className="progress-track">
                        <div style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                    <div className="progress-number">
                      {pct}
                      <span>%</span>
                      <small>
                        {teamName} · {year}
                      </small>
                    </div>
                    <button
                      className="text-button"
                      onClick={() => { scoreVisited.current=true; setPage("Score Analysis"); }}
                    >
                      View team results <ArrowUpRight size={15} />
                    </button>
                  </section>
                  <div className="question-toolbar">
                    <section className="question-selector panel">
                      <div className="section-header">
                        <h3 className="workflow-step-title">
                          <span className="step-number">1</span> Select a
                          question
                        </h3>
                        <span className="muted">
                          Explore the patterns behind each result
                        </span>
                      </div>
                      <div className="question-chips">
                        {boot.questions.map((q) => {
                          const p = analysis.progress.questions[q.id];
                          return (
                            <button
                              title={`${q.text} · Score ${format(scores.questions[q.id].mean)} out of 5. Ring: ${scoreTone(scores.questions[q.id].mean)} absolute score; not benchmark comparison.`}
                              key={q.id}
                              aria-label={`${q.id}: ${q.short}`}
                              aria-pressed={question === q.id}
                              style={
                                {
                                  "--score-ring": scoreColor(
                                    scores.questions[q.id].mean,
                                  ),
                                } as React.CSSProperties
                              }
                              className={`question-chip hierarchy-${hierarchyLabel(q.hierarchy).replaceAll(" ", "-")} ${question === q.id ? "selected" : ""}`}
                              onClick={() => {
                                setQuestion(q.id);
                                setPattern(-1);
                              }}
                            >
                              <span>{q.id}</span>
                              <small>
                                {p.total > 0 && p.done === p.total ? <Check size={10} /> : null}
                                {questionRelationships.filter(i => i.questions.includes(q.id)).length}
                              </small>
                            </button>
                          );
                        })}
                      </div>
                      <p className="score-ring-legend">
                        Questions with a red ring indicate a lower overall score, whereas questions with a green ring indicate a higher overall score.
                      </p>
                      <div className="hierarchy-legend">
                        <span>
                          <i className="h-basic" />
                          Basic needs
                        </span>
                        <span>
                          <i className="h-individual" />
                          Individual contribution
                        </span>
                        <span>
                          <i className="h-team" />
                          Teamwork
                        </span>
                        <span>
                          <i className="h-growth" />
                          Growth
                        </span>
                      </div>
                    </section>
                    <section className="question-progress panel">
                      <div className="section-overline">
                        QUESTION PROGRESS <CircleHelp size={13} />
                      </div>
                      <strong>
                        {qp?.done ?? 0}
                        <span> / {qp?.total ?? 0}</span>
                      </strong>
                      <div className="progress-track">
                        <div
                          style={{
                            width: `${percentage(qp?.done ?? 0, qp?.total ?? 0)}%`,
                          }}
                        />
                      </div>
                      <small>
                        {qp?.total
                          ? "Distinct issues addressed for " + question
                          : "No findings to address"}
                      </small>
                    </section>
                  </div>
                  <section
                    className={`explore panel${addressed ? " detection-addressed" : ""}`}
                  >
                    {addressed && (
                      <p className="addressed-label" role="status">
                        <Check size={14} /> Done · shared across{" "}
                        {active?.questions.join(", ")}
                      </p>
                    )}
                    <div className="explore-heading">
                      <div>
                        <div className="section-overline workflow-step-title">
                          <span className="step-number">2</span> REVIEW DETECTIONS
                        </div>
                        <h2>
                          Exploring <span>{question}</span>
                        </h2>
                      </div>
                      <div className="finding-meta">
                        {active && <TypeBadge type={active.type} />}
                        <span>
                          {pattern < 0
                            ? "Question overview"
                            : `${pattern + 1} of ${relationshipPatterns.length} relationship patterns`}
                        </span>
                        {active && pattern >= 0 && (
                          <RelationshipHistory team={team} year={year} finding={active}
                            onSelect={(selectedYear, findingId) => resumeFinding(team, selectedYear, findingId, active.questions[0])} />
                        )}
                      </div>
                    </div>
                    {pattern < 0 ? (
                      <>
                        <div className="question-statement">
                          <span className="question-tag" style={{background: hierarchyPalette(meta?.hierarchy ?? "").fill, borderColor: hierarchyPalette(meta?.hierarchy ?? "").stroke}}>{question}</span>
                          <div>
                            <small>
                              {hierarchyLabel(meta?.hierarchy ?? "")}
                            </small>
                            <h3>{meta?.text}</h3>
                          </div>
                        </div>
                        <div className="comparison-grid">
                          <div className="metric-section">
                            <span className="metric-label">TEAM SCORE</span>
                            <Gauge
                              value={scores.questions[question].mean}
                              size={140}
                            />
                          </div>
                          <div className="metric-section">
                            <span className="metric-label">
                              VS. HEALTHCARE BENCHMARK
                            </span>
                            <div className="large-gap">
                              <Gap value={scores.questions[question].gap} />
                            </div>
                            <small>
                              Benchmark{" "}
                              {format(
                                scores.questions[question].benchmark_mean,
                              )}{" "}
                              / 5
                            </small>
                            <span className="metric-footnote">
                              Pooled employee responses
                            </span>
                          </div>
                          <div className="metric-section percentile-metric">
                            <span className="metric-label">
                              HEALTHCARE PERCENTILE
                            </span>
                            <div className="percentile-ring">
                              <span className="percentile-value">{format(scores.questions[question].percentile)}</span>
                              <sup>th</sup>
                            </div>
                            <small>20 role-matched teams</small>
                          </div>
                          <div className="trend-section">
                            <span className="metric-label">
                              YOUR TEAM OVER TIME
                            </span>
                            <Trend data={scores} question={question} />
                            <div className="chart-legend">
                              <span>
                                <i />
                                Team
                              </span>
                              <span>
                                <i className="reference" />
                                Pooled benchmark
                              </span>
                            </div>
                          </div>
                        </div>
                        <div className="finding-caption">
                          {active ? (
                            <>
                              <span className="tiny-dot" />
                              {typeDescriptions[active.type]}
                            </>
                          ) : (
                            <>
                              <CircleHelp size={14} />
                              Descriptive results. This question does not have a
                              qualifying Score Difference finding.
                            </>
                          )}
                        </div>
                      </>
                    ) : active ? (
                      <>
                        <div className="network-context">
                          <span>{active.questions.join(" + ")}</span>
                        </div>
                        {active.type === "Unique Relationship" && active.questions.length === 3 && <p className="muted">All three pairs differ from their benchmark correlations in the same direction. This groups pairwise findings; it is not a joint three-variable test.</p>}
                        <p className="detection-description">{detectionDescription(active)}</p>
                        <Network finding={active} questions={boot.questions} />
                        <div className="network-footnote">
                          Relationships describe associations, not causal
                          directions.
                        </div>
                      </>
                    ) : (
                      <div className="empty-state">
                        No relationship patterns for this question.
                      </div>
                    )}
                    <div className="pattern-navigation">
                      <button
                        className="text-button"
                        disabled={pattern < 0}
                        onClick={() => setPattern((p) => p - 1)}
                      >
                        <ArrowLeft size={16} />
                        {pattern === 0
                          ? "Question overview"
                          : "Previous pattern"}
                      </button>
                      <button
                        className="primary-button"
                        disabled={pattern + 1 >= relationshipPatterns.length && !nextQuestion}
                        onClick={() => {
                          if(pattern+1<relationshipPatterns.length)setPattern(p=>p+1);
                          else if(nextQuestion){setQuestion(nextQuestion);setPattern(-1);}
                        }}
                      >
                        {pattern + 1 < relationshipPatterns.length ? "Next pattern" : "Next question"} <ArrowRight size={16} />
                      </button>
                    </div>
                    {active && boot.profile === "coordinator" && (
                      <button
                        className="evidence-button"
                        onClick={openEvidence}
                      >
                        <ChartNoAxesCombined size={14} />
                        View statistical evidence
                      </button>
                    )}
                  </section>
                  {active ? (
                    <>
                      <section
                        className={`panel details-panel${addressed ? " detection-addressed" : ""}`}
                      >
                        <div className="section-header">
                          <h3 className="workflow-step-title">
                            <span className="step-number">3</span> Detection
                            details
                          </h3>
                          <span className="muted">
                            {teamName} · {year} · {active.questions.join(" / ")}
                          </span>
                        </div>
                        {notesAI.historical && (
                          <div className="snapshot-banner" role="status">
                            Historical AI view ·{" "}
                            {new Date(
                              notesAI.historical.created_at,
                            ).toLocaleString()}{" "}
                            · {notesAI.historical.note_ids.length} saved notes
                            used. Later notes and completion have not changed.
                            Chat uses current context.
                            <button
                              className="text-button"
                              onClick={notesAI.current}
                            >
                              Return to current AI
                            </button>
                          </div>
                        )}
                        {(notesAI.loading || notesAI.generating) && (
                          <p role="status" className="ai-status">
                            <LoaderCircle className="spin" size={16} />
                            {notesAI.generating
                              ? notesAI.waiting
                                ? "Waiting for another AI request to finish before generating details…"
                                : "Generating detection details and three questions…"
                              : "Loading saved notes and AI…"}
                          </p>
                        )}
                        {notesAI.error && (
                          <div className="ai-error" role="alert">
                            <p>
                              {notesAI.saved ? "Note saved. " : ""}
                              IQ12 could not finish a verified explanation. Previous content and Saved Notes are preserved.
                            </p>
                            <details><summary>Why wasn't it shown?</summary><p>{notesAI.error}</p></details>
                            <button
                              className="secondary-button"
                              disabled={notesAI.blocked || busy}
                              onClick={() => generate(true)}
                            >
                              Retry AI generation
                            </button>
                          </div>
                        )}
                        {notesAI.notice && (
                          <div className="snapshot-banner" role="status">
                            {notesAI.notice}
                            <button className="text-button" onClick={notesAI.clearNotice}>Dismiss</button>
                          </div>
                        )}
                        {notesAI.pending &&
                          !notesAI.historical &&
                          !notesAI.generating && (
                            <p className="muted">
                              The current note context is not yet reflected in
                              this output. Refresh or retry AI generation.
                            </p>
                          )}
                        {generated ? (
                          <>
                            <div className="details-columns">
                              <div>
                                <span className="section-overline">
                                  WHAT THIS MEANS
                                </span>
                                <p>{generated.what_it_means}</p>
                              </div>
                              <div>
                                <span className="section-overline">
                                  WHY IT MATTERS
                                </span>
                                <p>{generated.why_it_matters}</p>
                              </div>
                              <div>
                                <span className="section-overline">
                                  POTENTIAL IMPACT
                                </span>
                                <p>{generated.potential_impact}</p>
                              </div>
                            </div>
                            <Sources citations={generated.citations} />
                          </>
                        ) : (
                          <div className="ai-invitation">
                            <Sparkles size={21} />
                            <div>
                              <strong>Put this finding in context</strong>
                              <p>
                                Generate an explanation grounded in engagement
                                research and healthcare references.
                              </p>
                            </div>
                            <button
                              className="secondary-button"
                              disabled={busy || notesAI.blocked}
                              onClick={() => generate()}
                            >
                              {busy ? (
                                <LoaderCircle className="spin" size={15} />
                              ) : (
                                <Sparkles size={15} />
                              )}
                              Generate details & questions
                            </button>
                          </div>
                        )}
                        {!!analysis?.legacy_records?.length && (
                          <details className="legacy-feedback">
                            <summary>
                              Preserved legacy feedback and completion history (
                              {analysis.legacy_records.length})
                            </summary>
                            <p>
                              Historical shared records, shown read-only. They
                              have not been assigned to individual v2 detections
                              or included in current progress.
                            </p>
                            {analysis.legacy_records.map((record, i) => (
                              <article key={i}>
                                <strong>
                                  {record.issue_id
                                    .split(":")
                                    .slice(2)
                                    .join(" · ")}{" "}
                                  · {record.addressed ? "Addressed" : "Open"} ·{" "}
                                  {record.record_kind}
                                </strong>
                                <small>
                                  {record.updated_at ?? record.created_at} ·{" "}
                                  {record.updated_by ?? record.actor}
                                </small>
                                <p>{record.feedback || "No feedback saved."}</p>
                              </article>
                            ))}
                          </details>
                        )}
                        {notesAI.preserved_feedback && (
                          <details className="legacy-feedback">
                            <summary>Preserved detection feedback</summary>
                            <p>
                              Read-only feedback saved before the Saved Notes
                              upgrade; included as prior context without
                              creating new notes.
                            </p>
                            <p>{notesAI.preserved_feedback.feedback}</p>
                          </details>
                        )}
                        <section className="detection-chat" aria-label="Understand this detection">
                          <div className="detection-chat-header">
                            <button type="button" className="chat-toggle" aria-expanded={chatExpanded}
                              aria-controls="detection-chat-body" onClick={()=>setChatExpanded(value=>!value)}>
                              <span>Understand this detection</span><ChevronDown size={18}/>
                            </button>
                            <button type="button" className="text-button clear-chat-button" disabled={!messages.length || busy || clearingChat}
                              onClick={()=>void clearChat()}><Trash2 size={14}/> Clear chat</button>
                          </div>
                          {chatExpanded && <div id="detection-chat-body" className="detection-chat-body">
                            <div className="chat-prompts">
                              <button type="button" onClick={()=>fillChatPrompt(dynamicsPrompt(active))}>Suggest Possible Dynamics</button>
                              <button type="button" onClick={()=>fillChatPrompt("If the detection is not discussed with employees, how might this affect their team and workplace?")}>Industry Impact</button>
                              <button type="button" onClick={()=>fillChatPrompt("Based on the detection, what are some additional questions I could ask the employees on this team?")}>Questions to Ask</button>
                            </div>
                            {(chatError || chatNotice) && <div ref={chatAlertRef}
                              className={`chat-alert ${chatError ? "chat-alert-error" : "chat-alert-info"}`}
                              role={chatError ? "alert" : "status"}>
                              <CircleHelp size={18}/><span>{chatError?.message ?? chatNotice}</span>
                              <div>
                                {chatError?.retry && <button className="secondary-button" onClick={()=>void send(chatRetryText,false)}>Retry</button>}
                                {chatError?.kind==="session" && <button className="secondary-button" onClick={()=>{const select=document.querySelector<HTMLSelectElement>('[aria-label="Manager view"]');select?.focus();select?.showPicker?.();}}>Select manager profile</button>}
                                <button className="icon-button" aria-label="Dismiss chat message" onClick={()=>{setChatError(null);setChatNotice("");}}><X size={16}/></button>
                              </div>
                            </div>}
                            <div ref={chatHistoryRef} className="chat-history" aria-live="polite"
                              onScroll={(event)=>{const el=event.currentTarget;followLatestRef.current=el.scrollHeight-el.clientHeight-el.scrollTop<72;}}>
                              {messages.map((m,i)=><div key={m.id ?? i} className={`chat-message ${m.role}`}>
                                <span>{m.role === "user" ? "YOU" : "IQ¹²"}</span>
                                <p>{m.content}</p><Sources citations={m.citations ?? []}/>
                              </div>)}
                            </div>
                            <label htmlFor="detection-chat-input">Ask IQ12 more questions about this detection.</label>
                            <div className="chat-input">
                              <textarea ref={chatInputRef} id="detection-chat-input" aria-label="Message IQ12"
                                value={message} onChange={e=>setMessage(e.target.value)}
                                onKeyDown={event=>{if(event.key==="Enter"&&!event.shiftKey&&!event.nativeEvent.isComposing&&event.nativeEvent.keyCode!==229){event.preventDefault();if(!event.repeat)void send();}}}
                                aria-describedby="chat-keyboard-hint" placeholder="Ask IQ12 about this detection…" maxLength={4000}/>
                              <button className="primary-button" aria-label="Send message"
                                disabled={busy || !message.trim()}
                                onClick={()=>void send()}>
                                {busy?<LoaderCircle size={17} className="spin"/>:<Send size={17}/>}</button>
                            </div>
                            <small id="chat-keyboard-hint">Enter to send · Shift + Enter for a new line</small>
                            <small className="muted">Keep notes free of employee names and sensitive information.</small>
                            <div className="ai-disclaimer">AI supports exploration. Your judgment and your team’s experience guide the next step.</div>
                          </div>}
                        </section>
                        <div className="feedback-actions">
                          <span className={addressed ? "addressed-label" : "muted"}>
                            {addressed ? <><Check size={14}/> Addressed</> : active.counts_toward_progress
                              ? "Addressed means reviewed by a manager, not a proven improvement."
                              : "Progress is tracked independently through the related relationships."}
                          </span>
                          {active.counts_toward_progress && <button className={addressed ? "secondary-button" : "primary-button"}
                            onClick={()=>saveStatus(!addressed)} disabled={saving}>
                            <Check size={15}/>{addressed ? "Reopen issue" : "Mark as addressed"}</button>}
                        </div>
                      </section>
                      <section className="panel suggestions-panel">
                        <div className="section-header">
                          <h3 className="workflow-step-title">
                            <span className="step-number">4</span> Questions to
                            start a conversation
                          </h3>
                          {generated && (
                            <button
                              className="text-button"
                              disabled={busy || notesAI.blocked}
                              onClick={() => generate(true)}
                            >
                              <RefreshCw size={14} />
                              Refresh questions
                            </button>
                          )}
                        </div>
                        <p className="section-description">
                          Explore {active.questions.join(" and ")} with your
                          team. Listen for experiences behind the numbers.
                        </p>
                        {generated ? (
                          <div className="suggestion-list">
                            {generated.questions.map((q, i) => (
                              <div key={i}>
                                <span>{String(i + 1).padStart(2, "0")}</span>
                                <p>{q}</p>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <p className="quiet-placeholder">
                            Your three suggested questions are generated
                            automatically for this detection. If generation
                            fails, use Retry AI generation.
                          </p>
                        )}
                      </section>
                      <section className="panel chat-panel">
                        <h3 className="notes-step-heading"><button type="button" className="chat-toggle" aria-expanded={notesExpanded}
                          aria-controls="saved-notes-body" onClick={()=>setNotesExpanded(value=>!value)}>
                          <span className="workflow-step-title"><span className="step-number">5</span> Share your observations</span><ChevronDown size={18}/>
                        </button></h3>
                        {notesExpanded && <div id="saved-notes-body">
                          <p className="section-description">Save your observations to refresh Detection Details and Suggested Questions with additional context from your employee conversations.</p>
                          <details className="saved-notes" key={active.id}>
                            <summary>{notesAI.notes.length ? `Saved Notes (${notesAI.notes.length})` : "No Saved Notes"}</summary>
                            {[...notesAI.notes].reverse().map(note=><div className="saved-note-row" key={note.note_id}>
                              <button className="text-button saved-note-preview" onClick={()=>setNotePreview(note)}>
                                <time dateTime={note.saved_at}>{new Date(note.saved_at).toLocaleString()}</time>
                                <span>{note.text.length>100 ? note.text.slice(0,100)+"…" : note.text}</span>
                              </button>
                              <button className="icon-button" aria-label="Restore AI snapshot"
                                title={note.snapshot_id ? "Restore the first successful AI output using this note and its predecessors" : "No successful AI snapshot was recorded for this note"}
                                disabled={!note.snapshot_id || notesAI.blocked}
                                onClick={()=>note.snapshot_id && notesAI.restore(note.snapshot_id)}><History size={18}/></button>
                              <button className="icon-button" aria-label="Delete Saved Note" title="Delete this Saved Note"
                                disabled={notesAI.blocked} onClick={()=>{
                                  if(window.confirm("Delete this Saved Note permanently?")) void notesAI.deleteNote(note.note_id);
                                }}><Trash2 size={17}/></button>
                              {!note.snapshot_id && <small>AI snapshot not available</small>}
                            </div>)}
                          </details>
                          {notesAI.saved && <p className="note-confirmation" role="status">Note saved. {notesAI.generating ? "Updating AI automatically…" : ""}</p>}
                          <div className="feedback-row">
                            <label htmlFor="feedback">What did you learn from your team? Type in feedback to help improve generated responses
                              <small>Optional · shared with authorized managers of this team</small>
                            </label>
                            <textarea id="feedback" aria-label="Team feedback notes" value={notesAI.draft}
                              onChange={e=>notesAI.setDraft(e.target.value)} aria-describedby="feedback-privacy"
                              placeholder="What did you learn from your team? Type in feedback to help improve generated responses"
                              maxLength={4000}/>
                            <small id="feedback-privacy" className="muted">Keep notes free of employee names and sensitive information.</small>
                            <div className="notes-save-action"><button className="secondary-button"
                              disabled={notesAI.blocked || !notesAI.draft.trim()} onClick={()=>notesAI.saveNote()}>
                              {notesAI.saved ? <><Check size={14}/> Saved</> : "Save notes"}
                            </button></div>
                          </div>
                        </div>}
                      </section>
                    </>
                  ) : (
                    <section className="panel empty-state">
                      <BookOpen size={24} />
                      <h3>Start with your team’s results</h3>
                      <p>
                        {relationshipPatterns.length
                          ? "Select Next pattern to explore relationship findings for this question."
                          : "There are no qualifying findings for this question. You can still review its score and history."}
                      </p>
                    </section>
                  )}
                </>
              )}
              {page === "Score Analysis" && (
                <>
                  <div className="score-cards">
                    <section className="panel">
                      <span className="section-overline">
                        OVERALL ENGAGEMENT SCORE <CalculationHelp label="How overall engagement is calculated" text="Average each employee’s Q01–Q12 responses, then average across employees in the selected scope and year. Q00 satisfaction is excluded. Calculations use unrounded values."/>
                      </span>
                      <div className="score-card-content">
                        <Gauge value={scores.overall} size={145} />
                        <div className="mini-trend">
                          <Trend data={scores} />
                          {previous !== undefined ? (
                            <span>
                              <Gap value={scores.overall - previous} /> since{" "}
                              {comparisonYear}
                            </span>
                          ) : (
                            <small>No previous survey wave</small>
                          )}
                        </div>
                      </div>
                      <small>
                        Q01–Q12 · {scores.respondents.toLocaleString()}{" "}
                        respondents
                      </small>
                    </section>
                    <section className="panel">
                      <span className="section-overline">
                        HEALTHCARE INDUSTRY PERCENTILE <CalculationHelp label="How healthcare percentile is calculated" text="100 × (reference units below the unrounded score + half of tied units) ÷ 20. All teams uses equally weighted benchmark organizations; an individual team uses one exact-role team per organization. Each comparison uses its own survey year."/>
                      </span>
                      <div className="hero-percentile">
                        {format(scores.overall_percentile)}
                        <sup>th</sup>
                        <ArrowUpRight size={24} />
                      </div>
                      <p>
                        {teamName === "All teams"
                          ? "Willowmere Health"
                          : teamName}{" "}
                        relative to 20 healthcare{" "}
                        {team === "all"
                          ? "organizations"
                          : "role-matched teams"}
                        .
                      </p>
                      <small>{scores.percentile_definition}</small>
                      <p className="percentile-change">{previousWave ? <>Previous ({comparisonYear}): {format(previousWave.overall_percentile)}th · Change: <Gap value={scores.overall_percentile-previousWave.overall_percentile}/></> : "No previous survey wave"}</p>
                    </section>
                    <section className="panel">
                      <span className="section-overline">
                        EMPLOYEE ENGAGEMENT LEVEL <CalculationHelp label="How engagement categories are calculated" text="Each employee’s unrounded Q01–Q12 average: 4–5 Engaged; 3 to below 4 Not engaged; 1 to below 3 Actively disengaged. Percentages divide category counts by respondents. These are descriptive survey categories, not individual performance judgments."/>
                      </span>
                      <div className="engagement-levels">
                        {[
                          ["engaged", "Engaged"],
                          ["not_engaged", "Not engaged"],
                          ["actively_disengaged", "Actively disengaged"],
                        ].map(([key, label]) => (
                          <div key={key} className={key}>
                            <span className="level-face">
                              {React.createElement(key === "engaged" ? UsersRound : key === "not_engaged" ? UserRound : UserRoundX, {size:24, strokeWidth:1.6, "aria-hidden":true})}
                            </span>
                            <strong>
                              {format(
                                (100 * scores.levels[key]) / scores.respondents,
                              )}
                              <small>%</small>
                            </strong>
                            <span>{label}</span>
                            <small>{scores.levels[key]} employees</small><small>{previousWave ? `${comparisonYear}: ${previousWave.levels[key]} employees` : 'No earlier wave'}</small>
                          </div>
                        ))}
                      </div>
                      <small>
                        Engaged to actively disengaged:{" "}
                        {scores.levels.actively_disengaged
                          ? format(
                              scores.levels.engaged /
                                scores.levels.actively_disengaged,
                            ) + ":1"
                          : "No actively disengaged respondents"}
                      </small>
                    </section>
                  </div>
                  <section className="panel score-overview">
                    <div className="section-header">
                      <div>
                        <h2>
                          Q<sup>12</sup> survey overview
                        </h2>
                        <p className="section-description">
                          Question-level scores, historical changes, and
                          healthcare comparisons.
                        </p>
                      </div>
                      <span className="muted">
                        {teamName} · {year}
                      </span>
                    </div>
                    <div className="table-scroll" role="region" aria-label="Survey question scores; scroll horizontally for all columns" tabIndex={0}>
                      <table>
                        <thead>
                          <tr>
                            <th>ITEM / STATEMENT</th>
                            <th>AVERAGE SCORE</th>
                            <th>CHANGE</th>
                            <th>HEALTHCARE PERCENTILE <CalculationHelp label="How question percentile is calculated" text="100 × (reference units below this unrounded question mean + half of tied units) ÷ 20. Equal organization weighting, or exact-role team weighting, one team per organization."/></th>
                            <th>DETAILS</th>
                          </tr>
                        </thead>
                        <tbody>
                          {boot.questions.map((q) => {
                            const score = scores.questions[q.id];
                            const prior = scores.history.find(
                              (h) => h.year === comparisonYear,
                            )?.questions[q.id];
                            return (
                              <tr key={q.id}>
                                <td>
                                  <span
                                    className={`small-question hierarchy-${hierarchyLabel(q.hierarchy).replaceAll(" ", "-")}`}
                                  >
                                    {q.id}
                                  </span>
                                  <div>
                                    <small>{hierarchyLabel(q.hierarchy)}</small>
                                    {q.text}
                                  </div>
                                </td>
                                <td>
                                  <strong
                                    style={{ color: scoreColor(score.mean) }}
                                  >
                                    {format(score.mean)}
                                  </strong>
                                  <span className="mini-score-track">
                                    <i
                                      style={{
                                        width: `${(score.mean / 5) * 100}%`,
                                        backgroundColor: scoreColor(score.mean),
                                      }}
                                    />
                                  </span>
                                </td>
                                <td>
                                  {prior === undefined ? (
                                    "—"
                                  ) : (
                                    <Gap value={score.mean - prior} />
                                  )}
                                </td>
                                <td>
                                  <span className="percentile-chip">
                                    {ordinal(score.percentile)}
                                  </span>
                                </td>
                                <td>
                                  <button
                                    className="primary-button view-details-button"
                                    aria-label={`View ${q.id} details`}
                                    onClick={() => setQuestionModal(q.id)}
                                  >
                                    View More Details
                                  </button>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </section>
                  <section className="panel hierarchy-notes" aria-labelledby="hierarchy-notes-heading">
                    <div className="section-header"><div><h2 id="hierarchy-notes-heading">IQ<sup>12</sup> notes</h2><p className="section-description">Concise context for each engagement hierarchy in the selected team and survey year.</p></div></div>
                    <div className="overall-satisfaction-note"><ScoreNotesCard key={`${team}:${year}:Overall Satisfaction`} group="Overall Satisfaction" note={scoreNotes["Overall Satisfaction"]} status={scoreNoteStatus["Overall Satisfaction"]} busy={busy || !!scoreNoteStatus["Overall Satisfaction"]?.loading} generate={refresh=>void generateScoreNotes("Overall Satisfaction",refresh)}/></div>
                    <div className="hierarchy-notes-grid">
                      {["Basic Needs","Individual Contribution","Teamwork","Growth"].map(group=><ScoreNotesCard key={`${team}:${year}:${group}`} group={group} note={scoreNotes[group]} status={scoreNoteStatus[group]} busy={busy || !!scoreNoteStatus[group]?.loading} generate={refresh=>void generateScoreNotes(group,refresh)}/>) }
                    </div>
                  </section>
                  <section className="panel team-performance">
                    <div className="section-header">
                      <div>
                        <h2>Team performance</h2>
                        <p className="section-description">
                          {scores.organization_means
                            ? "Each dot shows a team’s average question score on the 1–5 scale. Colors identify teams; triangles show the organization-wide average."
                            : "Each dot shows your authorized team’s average question score on the 1–5 scale."}
                        </p>
                      </div>
                      <button
                        className="text-button"
                        onClick={() =>
                          goProgress(
                            team === "all" ? boot.teams[0].team_id : team,
                          )
                        }
                      >
                        Explore team progress <ArrowUpRight size={16} />
                      </button>
                    </div>
                    <div className="team-performance-body">
                      <DotPlot data={scores} />
                      {performanceTeam && (
                        <aside className="team-performance-details">
                          <div className="section-overline">
                            TEAM PERFORMANCE DETAILS
                          </div>
                          <h3>{performanceTeam.team_name}</h3>
                          <Gauge value={performanceTeam.overall} size={130} />
                          {performanceNoteStatus?.loading && (
                            <p role="status">Generating team notes…</p>
                          )}
                          {performanceNoteStatus?.error && (
                            <p className="ai-error" role="alert">
                              {performanceNoteStatus.error}
                            </p>
                          )}
                          {performanceNote ? (
                            <>
                              <p>{performanceNote.what_it_means}</p>
                              <Sources citations={performanceNote.citations} />
                            </>
                          ) : performanceNoteStatus?.error ? (
                            <button
                              className="text-button"
                              disabled={busy}
                              onClick={() =>
                                generateScoreNotes("Team Performance", false, performanceTeam.team_id)
                              }
                            >
                              <Sparkles size={13} />
                              Retry team notes
                            </button>
                          ) : !performanceNoteStatus?.loading && (
                            <p role="status">Preparing team notes…</p>
                          )}
                          <button
                            className="secondary-button"
                            onClick={() => goProgress(performanceTeam.team_id)}
                          >
                            Explore engagement <ArrowRight size={13} />
                          </button>
                        </aside>
                      )}
                    </div>
                  </section>
                </>
              )}
              {page === "Home" && (
                <>
                  <div className="welcome-banner">
                    <div>
                      <div className="section-overline">
                        YOUR TEAM’S NEXT CHAPTER
                      </div>
                      <h2>
                        Uncover the Relationships.
                        <br />
                        Find a Solution.
                      </h2>
                      <p>
                        Explore the results. Follow the connections.
                        <br />
                        Listen to the people behind them.
                      </p>
                      <button
                        className="primary-button"
                        onClick={() =>
                          goProgress(
                            team === "all" ? boot.teams[0].team_id : team,
                          )
                        }
                      >
                        Go to Engagement Progress <ArrowRight size={16} />
                      </button>
                    </div>
                    <div className="home-relationships" aria-label="Displayed relationship detection counts">
                      {[2, 3].map(size => <section key={size} aria-label={`${size}-question relationships`}>
                        <svg viewBox="0 0 160 120" aria-hidden="true">
                          {size === 2 ? <line x1="35" y1="60" x2="125" y2="60" /> : <path d="M80 24 L30 98 L130 98 Z" />}
                          {(size === 2 ? [[35,60],[125,60]] : [[80,24],[30,98],[130,98]]).map(([cx,cy],i) => <circle key={i} cx={cx} cy={cy} r="12" />)}
                        </svg>
                        <p>{currentOverview.length ? `${homeRelationships.filter(i => i.questions.length === size).length} Detections Found` : "Loading detections…"}</p>
                      </section>)}
                    </div>
                  </div>
                  <div className="home-grid">
                    <section className="panel">
                      <div className="section-header">
                        <h3>Your current progress</h3>
                        <span className="muted">{year} survey</span>
                      </div>
                      <div className="team-progress-list">
                        {currentOverview.map(({ team: t, analysis: a }) => (
                          <button
                            key={t.team_id}
                            onClick={() => goProgress(t.team_id)}
                          >
                            <span>{t.team_name}</span>
                            <div className="progress-track">
                              <div
                                style={{
                                  width: `${percentage(a.progress.done, a.progress.total)}%`,
                                }}
                              />
                            </div>
                            <small>
                              {a.progress.done}/{a.progress.total}
                            </small>
                            <ArrowUpRight size={15} />
                          </button>
                        ))}
                      </div>
                    </section>
                    <section className="panel">
                      <div className="section-header">
                        <h3>Continue where you left off</h3>
                        <ClipboardCheck size={17} />
                      </div>
                      {upNext.length > 0 && (
                        <div className="up-next">
                          <div className="section-overline">
                            YOUR NEXT CONVERSATIONS
                          </div>
                          {upNext.map((n) => (
                            <button
                              className="activity-row"
                              key={n.finding.id}
                              onClick={() => {
                                resumeFinding(n.team.team_id, year, n.finding.id, n.question);
                              }}
                            >
                              <span className="small-question">
                                {n.question}
                              </span>
                              <div>
                                <strong>{n.team.team_name}</strong>
                                <small>
                                  {n.finding.type} ·{" "}
                                  {n.finding.questions.join(" / ")}
                                </small>
                              </div>
                              <ArrowUpRight size={16} />
                            </button>
                          ))}
                        </div>
                      )}
                      {lastDetections.length > 0 && (
                        <div className="up-next last-detections">
                          <div className="section-overline">YOUR LAST DETECTIONS</div>
                        {lastDetections.map((entry) => (
                          <button
                            className="activity-row"
                            key={entry.findingId}
                            onClick={() => {
                              resumeFinding(entry.teamId, entry.year, entry.findingId,entry.question);
                            }}
                          >
                            <span className="small-question">{entry.question}</span>
                            <div>
                              <strong>{boot.teams.find(item=>item.team_id===entry.teamId)?.team_name} · {entry.year}</strong>
                              <small>{entry.type} · {entry.questions.join(" / ")}</small>
                            </div>
                            <ArrowUpRight size={16} />
                          </button>
                        ))}
                        </div>
                      )}
                      {!upNext.length && !lastDetections.length && (
                        <div className="empty-activity">
                          <BookOpen size={30} />
                          <h3>A fresh place to begin</h3>
                          <p>
                            As you explore findings and record conversations,
                            your recent work will appear here.
                          </p>
                        </div>
                      )}
                      <div className="home-assistant">
                        <MessageCircle size={20} />
                        <h3>
                          Chat with IQ<sup>12</sup>
                        </h3>
                        <p>
                          Open a team’s Engagement Progress to explore its
                          findings with your assistant.
                        </p>
                        <button
                          className="text-button"
                          onClick={() =>
                            goProgress(
                              team === "all" ? boot.teams[0].team_id : team,
                            )
                          }
                        >
                          Open Engagement Progress <ArrowRight size={14} />
                        </button>
                        <details><summary>About the Assistant</summary><p>IQ¹² uses GWU Azure OpenAI with selected team, year, finding, saved conversations and workplace reference passages. It helps explore results and questions; it does not calculate detections, prove causes, or mark issues addressed. Review source titles and pages. Home itself makes no AI request.</p></details>
                      </div>
                    </section>
                  </div>
                  <section className="panel">
                    <div className="section-header results-header">
                      <div><h2>Your results</h2><p className="section-description">Results compare all authorized teams in this survey year. Progress, recent activity and next conversations follow the team filter.</p></div>
                      <div className="result-tabs" role="tablist" aria-label="Your results view">
                        <button role="tab" aria-selected={homeResultView==="scores"} onClick={()=>setHomeResultView("scores")}>Score Heatmap</button>
                        <button role="tab" aria-selected={homeResultView==="detections"} onClick={()=>setHomeResultView("detections")}>Detection Heatmap</button>
                      </div>
                    </div>
                    {homeResultView==="detections" ? (overview.length ? <DetectionHeatmap data={scores} analyses={overview.map(item=>item.analysis)}/> : <p role="status">Loading detection involvement…</p>) : <TeamScoreHeatmap data={scores} />}
                  </section>
                </>
              )}
              <footer className="page-footer">
                <span>
                  IQ<sup>12</sup> · Built around your people.
                </span>
                <span>Willowmere Health · {year} survey</span>
              </footer>
            </>
          )}
        </main>
      </div>
      {notePreview && (
        <Modal title="Saved note" close={() => setNotePreview(null)}>
          <p>
            <time dateTime={notePreview.saved_at}>
              {new Date(notePreview.saved_at).toLocaleString()}
            </time>{" "}
            ·{" "}
            {notePreview.saved_by === "coordinator"
              ? "Cross-team manager"
              : (boot?.teams.find((t) => t.team_id === notePreview.saved_by)
                  ?.team_name ?? "Team manager")}
          </p>
          <p className="saved-note-full">{notePreview.text}</p>
        </Modal>
      )}
      {evidence && (
        <Modal
          title="Internal statistical evidence"
          close={() => setEvidence(null)}
        >
          <div className="evidence-intro">
            <TypeBadge type={evidence.finding.type} />
            <h3>
              {boot?.teams.find((t) => t.team_id === evidence.finding.team_id)
                ?.team_name ?? "Selected team"}{" "}
              · {evidence.finding.year} ·{" "}
              {evidence.finding.questions.join(" / ")}
            </h3>
            <p>{evidence.benchmark_definition}</p>
            <small>
              Technical diagnostics · Welch α ={" "}
              {evidence.active_alpha}{(evidence.qualification_policy.unique_adjustment === "BH" || evidence.qualification_policy.bh_family_size === 78) ? " · Unique uses Fisher BH-FDR q = 0.05 (78 pairs per team/year)" : " · Unique uses raw Fisher p ≤ 0.05"}. These exploratory comparisons do not
              establish causation.
            </small>
          </div>
          {(evidence.qualification_policy.unique_adjustment === "BH" || evidence.qualification_policy.bh_family_size === 78) ? <p className="muted">Unique qualification uses BH-adjusted p ≤ 0.05 over all 78 Fisher tests in this team/year. Raw Fisher p alone does not qualify Unique. Welch remains unadjusted at p ≤ 0.05.</p> : <details><summary>Diagnostic sensitivity (does not change qualification)</summary><p>Active alpha remains 0.05. These Welch/Fisher candidate comparisons do not select a tier, relax Connected criteria, or affect display or progress.</p><div className="table-scroll"><table><thead><tr><th>Type / questions</th>{[.05,.10,.15,.20].map(a=><th key={a}>p ≤ {a.toFixed(2)}</th>)}</tr></thead><tbody>{evidence.diagnostics?.candidates.map((i:any)=><tr key={i.id}><td>{i.type} · {i.questions.join(' / ')}</td>{[.05,.10,.15,.20].map(a=><td key={a}>{i.qualifies_at[String(a)]?'Yes':'No'}</td>)}</tr>)}</tbody></table></div></details>}
          {Object.entries(evidence.finding.scores).map(
            ([q, s]: [string, any]) => (
              <div className="evidence-card" key={q}>
                <h4>{q} · Score comparison</h4>
                <dl>
                  {[
                    [
                      "Team / benchmark means",
                      `${technicalFormat(s.team_mean)} / ${technicalFormat(s.benchmark_mean)}`,
                    ],
                    ["Score gap", technicalFormat(s.gap)],
                    [
                      "Direction",
                      s.gap > 0
                        ? "Above benchmark"
                        : s.gap < 0
                          ? "Below benchmark"
                          : "Equal to benchmark",
                    ],
                    [
                      "Team / benchmark sample sizes",
                      `${s.team_n} / ${s.benchmark_n}`,
                    ],
                    [
                      "Sample variances",
                      `${technicalFormat(s.team_variance)} / ${technicalFormat(s.benchmark_variance)}`,
                    ],
                    ["Welch t statistic", technicalFormat(s.t_statistic)],
                    ["Degrees of freedom", technicalFormat(s.df)],
                    [
                      "Two-sided p-value",
                      s.p_value?.toExponential(5) ?? "Not evaluable",
                    ],
                  ].map(([k, v]) => (
                    <div key={k}>
                      <dt>{k}</dt>
                      <dd>{v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            ),
          )}
          {evidence.finding.edges.map((e: any) => (
            <div className="evidence-card" key={e.a + e.b}>
              <h4>
                {e.a} / {e.b} ·{" "}
                {evidence.finding.type === "Unique Relationship"
                  ? "Fisher r-to-z"
                  : "Pearson relationship"}
              </h4>
              <dl>
                {Object.entries(e)
                  .filter(([k]) => !["a", "b"].includes(k))
                  .map(([k, v]) => (
                    <div key={k}>
                      <dt>{k.replaceAll("_", " ")}</dt>
                      <dd>
                        {typeof v === "number"
                          ? Number.isInteger(v) && k.endsWith("_n")
                            ? String(v)
                            : technicalFormat(v)
                          : String(v ?? "Not evaluable")}
                      </dd>
                    </div>
                  ))}
              </dl>
              {evidence.finding.type.startsWith("Connected") && (
                <small>
                  Qualification: every included question has the specified score
                  direction, every included item's two-sided Welch p-value is at
                  most 0.05, and every team correlation is strictly greater than
                  {evidence.qualification_policy.connected_r_min_exclusive.toFixed(2)}. No Fisher qualification.
                </small>
              )}
            </div>
          ))}
        </Modal>
      )}
      {questionModal && scores && (
        <Modal
          title={`${questionModal} · ${boot?.questions.find((q) => q.id === questionModal)?.short}`}
          close={() => setQuestionModal("")}
        >
          <p>{boot?.questions.find((q) => q.id === questionModal)?.text}</p>
          <div className="modal-metrics">
            <div>
              <small>Mean</small>
              <strong>{format(scores.questions[questionModal].mean)}</strong>
            </div>
            <div>
              <small>Standard deviation</small>
              <strong>{format(scores.questions[questionModal].std)}</strong>
            </div>
            <div>
              <small>Valid responses</small>
              <strong>{scores.questions[questionModal].n}</strong>
            </div>
          </div>
          <h4>Response distribution</h4>
          {scores.questions[questionModal].distribution.map((n, i) => (
            <div className="distribution-row" key={i}>
              <span>{i + 1}</span>
              <div>
                <i
                  style={{
                    width: `${(n / scores.respondents) * 100}%`,
                    background: [
                      "#b88174",
                      "#c5a17e",
                      "#cebd8a",
                      "#a9b18c",
                      "#788e69",
                    ][i],
                  }}
                />
              </div>
              <small>
                {format((n / scores.respondents) * 100, 1)}% · {n}
              </small>
            </div>
          ))}
          <Trend data={scores} question={questionModal} />
        </Modal>
      )}
      {access && (
        <Modal title="Team manager access" close={() => setAccess(null)}>
          <p>
            Choose which team managers can explore their team’s results,
            findings, and conversations.
          </p>
          {access.map((t) => (
            <div className="access-row" key={t.team_id}>
              <div>
                <strong>{t.team_name}</strong>
                <small>Team manager</small>
              </div>
              <button
                className={t.enabled ? "toggle enabled" : "toggle"}
                aria-label={`Access for ${t.team_name}`}
                aria-pressed={t.enabled}
                onClick={async () => {
                  try {
                    await api("/access/" + t.team_id, { enabled: !t.enabled });
                    setAccess((p) =>
                      p!.map((x) =>
                        x.team_id === t.team_id
                          ? { ...x, enabled: !x.enabled }
                          : x,
                      ),
                    );
                  } catch (e) {
                    setError((e as Error).message);
                  }
                }}
              >
                <i />
              </button>
            </div>
          ))}
        </Modal>
      )}
    </div>
  );
}
function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: React.ReactNode;
}) {
  const dialog=useRef<HTMLDialogElement>(null);
  const headingId=useId();
  useEffect(()=>{
    const opener=document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const element=dialog.current!;
    element.showModal();
    return()=>{
      element.close();
      if(opener?.isConnected)opener.focus();
    };
  },[]);
  return createPortal(
    <dialog ref={dialog} className="modal-overlay native-modal" aria-modal="true" aria-labelledby={headingId}
      onCancel={event=>{event.preventDefault();close();}}
      onClick={event=>{if(event.target===event.currentTarget)close();}}>
      <section className="modal">
        <div className="modal-heading">
          <h2 id={headingId}>{title}</h2>
          <button aria-label="Close dialog" className="icon-button" onClick={close}><X size={19}/></button>
        </div>
        {children}
      </section>
    </dialog>,document.body
  );
}

function DotPlot({ data }: { data: ScoreSummary }) {
  const teams = Array.from(new Map(data.team_scores.map(t => [t.team_id, t])).values());
  const teamIdsKey = JSON.stringify(teams.map(t => t.team_id).sort());
  const [hiddenTeams, setHiddenTeams] = useState<Set<string>>(() => new Set());
  // A new authorized team list starts fully visible. Selection lasts only for
  // this mounted chart; nothing is persisted or fetched here.
  useEffect(() => setHiddenTeams(new Set()), [teamIdsKey]);
  const toggleTeam = (id: string) => setHiddenTeams(previous => {
    const next = new Set(previous);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    return next;
  });
  return (
    <div className="dotplot" role="region" aria-label="Team performance chart; scroll horizontally for all scores" tabIndex={0}>
      <p className="dotplot-help">Click a team name to hide or show it in the chart.</p>
      <div className="dotplot-legend" role="group" aria-label="Visible teams">
        {teams.map(t => (
          <button
            key={t.team_id}
            type="button"
            className="dotplot-team"
            aria-pressed={!hiddenTeams.has(t.team_id)}
            title={`${hiddenTeams.has(t.team_id) ? "Show" : "Hide"} ${t.team_name}`}
            onClick={() => toggleTeam(t.team_id)}
          >
            <i style={{ background: teamColor(t.team_id) }} />
            {t.team_name}
          </button>
        ))}
        {data.organization_means && (
          <span>
            <svg width="8" height="8" viewBox="0 0 8 8" aria-hidden="true" focusable="false">
              <path d="M4,0 l-4,8 h8 Z" fill="#ac8171" />
            </svg>
            Organization mean
          </span>
        )}
        <button type="button" className="text-button dotplot-show-all" onClick={() => setHiddenTeams(new Set())}>
          Show All
        </button>
        <button type="button" className="text-button dotplot-clear-all" onClick={() => setHiddenTeams(new Set(teams.map(team=>team.team_id)))}>
          Clear All
        </button>
      </div>
      <svg
        viewBox="0 0 900 365"
        role="img"
        aria-label="Question scores by team on a one-to-five scale"
      >
        <rect
          x="80"
          y="10"
          width="380"
          height="325"
          fill="#ad7567"
          opacity=".06"
        />
        <rect
          x="460"
          y="10"
          width="190"
          height="325"
          fill="#b89a5c"
          opacity=".07"
        />
        <rect
          x="650"
          y="10"
          width="190"
          height="325"
          fill="#657d59"
          opacity=".08"
        />
        {[1, 2, 3, 4, 5].map((n) => (
          <g key={n}>
            <line
              x1={80 + (n - 1) * 190}
              x2={80 + (n - 1) * 190}
              y1="10"
              y2="335"
              stroke="#e1e5db"
              strokeDasharray="3 5"
            />
            <text
              x={80 + (n - 1) * 190}
              y="358"
              textAnchor="middle"
              className="chart-small"
            >
              {n}
            </text>
          </g>
        ))}
        {Object.keys(data.questions).map((q, i) => (
          <g key={q}>
            <text x="25" y={27 + i * 25} className="chart-small">
              {q}
            </text>
            {teams.filter(t => !hiddenTeams.has(t.team_id)).map(t => (
              <circle
                key={t.team_id}
                data-team-id={t.team_id}
                cx={80 + (t.means[q] - 1) * 190}
                cy={23 + i * 25}
                r="4"
                fill={teamColor(t.team_id)}
                opacity=".85"
                stroke="#46543f"
                strokeWidth="1.5"
              >
                <title>
                  {t.team_name} · {q}: {format(t.means[q])}
                </title>
              </circle>
            ))}
            {data.organization_means && (
              <path
                d={`M${80 + (data.organization_means[q] - 1) * 190},${18 + i * 25} l-4,8 h8 Z`}
                fill="#ac8171"
              >
                <title>
                  Organization mean: {format(data.organization_means[q])}
                </title>
              </path>
            )}
          </g>
        ))}
      </svg>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);

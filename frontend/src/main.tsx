import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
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
  LoaderCircle,
  MessageCircle,
  RefreshCw,
  Send,
  Settings2,
  ShieldCheck,
  Sparkles,
  Users,
  X,
} from "lucide-react";
import { api, params } from "./api";
import type {
  Analysis,
  Bootstrap,
  Citation,
  Details,
  Finding,
  Message,
  ScoreSummary,
  Team,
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
} from "./components";
import "./style.css";

type Page = "Home" | "Score Analysis" | "Engagement Progress";
function App() {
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
  const [generations, setGenerations] = useState<Record<string, Details>>({}),
    [busy, setBusy] = useState(false),
    [feedback, setFeedback] = useState(""),
    [saved, setSaved] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]),
    [message, setMessage] = useState("");
  const [evidence, setEvidence] = useState<any>(null),
    [questionModal, setQuestionModal] = useState(""),
    [access, setAccess] = useState<Team[] | null>(null);
  const [overview, setOverview] = useState<
      { team: Team; analysis: Analysis }[]
    >([]),
    [activity, setActivity] = useState<any[]>([]),
    [viewMode, setViewMode] = useState<"scores" | "relationships">("scores");
  const [scoreNotes, setScoreNotes] = useState<Record<string, Details>>({});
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
      setBoot(data);
      setTeam(data.teams[0].team_id);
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
    setSaved(false);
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
    Promise.all(
      boot.teams.map(async (t) => ({
        team: t,
        analysis: await api<Analysis>("/analysis?" + params(t.team_id, year)),
      })),
    )
      .then((x) => {
        if (live) setOverview(x);
      })
      .catch((e) => setError(e.message));
    api<any[]>("/activity").then((x) => {
      if (live) setActivity(x);
    });
    return () => {
      live = false;
    };
  }, [boot, page, year]);
  const meta = boot?.questions.find((q) => q.id === question);
  const relevant =
    analysis?.team_id === team && analysis.year === year
      ? analysis.inventory.filter((i) => i.questions.includes(question))
      : [];
  const relationshipPatterns = relevant.filter(
    (i) =>
      i.type !== "Score Difference" &&
      (i.type !== "Unique Relationship" || i.primary_representation),
  );
  const scoreFinding = relevant.find((i) => i.type === "Score Difference");
  const active: Finding | undefined =
    pattern < 0 ? scoreFinding : relationshipPatterns[pattern];
  const chatScope = useRef("");
  chatScope.current = `${team}:${year}:${question}:${active?.id ?? ""}`;
  const generated = active ? generations[active.id] : undefined;
  const state = active ? analysis?.states[active.issue_id] : undefined;
  const addressed = Boolean(state?.addressed);
  const qp = analysis?.progress.questions[question];
  const pct = analysis
    ? percentage(analysis.progress.done, analysis.progress.total)
    : 0;
  const teamName =
    team === "all"
      ? "All teams"
      : (boot?.teams.find((t) => t.team_id === team)?.team_name ?? "");
  useEffect(() => {
    setFeedback(state?.feedback ?? "");
    setSaved(false);
  }, [active?.id, state?.feedback]);
  useEffect(() => {
    if (!active) return;
    let live = true;
    const id = active.id;
    api<{ available: boolean; details: Details | null }>(
      "/ai/details/cached?" + params(team, year, id),
    )
      .then((result) => {
        if (live && result.available && result.details) {
          setGenerations((previous) => ({
            ...previous,
            [id]: result.details!,
          }));
        }
      })
      .catch((e) => {
        if (live) setError(e.message);
      });
    return () => {
      live = false;
    };
  }, [active?.id, state?.feedback, team, year]);
  useEffect(() => {
    setMessages([]);
    setMessage("");
    if (!active) return;
    let live = true;
    api<Message[]>("/ai/history?" + params(team, year, active.id))
      .then((data) => {
        if (live) setMessages(data);
      })
      .catch((e) => {
        if (live) setError(e.message);
      });
    return () => {
      live = false;
    };
  }, [active?.id, team, year]);
  async function generate(refresh = false) {
    if (!active || busy) return;
    const id = active.id;
    setBusy(true);
    setError("");
    try {
      const result = await api<Details>(
        "/ai/details?" + params(team, year, id),
        { refresh },
      );
      setGenerations((p) => ({ ...p, [id]: result }));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function saveStatus(done = addressed) {
    if (!active) return;
    try {
      const result = await api<Analysis>(
        "/status?" + params(team, year, active.id),
        { addressed: done, feedback },
      );
      setAnalysis(result);
      setSaved(true);
      if (feedback !== (state?.feedback ?? "")) {
        setGenerations((p) => {
          const copy = { ...p };
          delete copy[active.id];
          return copy;
        });
      }
    } catch (e) {
      setError((e as Error).message);
    }
  }
  async function send() {
    if (!active || !message.trim() || busy) return;
    setBusy(true);
    setError("");
    const text = message;
    const requestScope = chatScope.current;
    try {
      const result = await api<{ answer: string; citations: Citation[] }>(
        "/ai/chat?" + params(team, year, active.id),
        { message: text, question },
      );
      if (chatScope.current !== requestScope) return;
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
    } catch (e) {
      if (chatScope.current === requestScope) setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function openEvidence() {
    if (!active) return;
    try {
      setEvidence(await api("/evidence?" + params(team, year, active.id)));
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
    setTeam(id);
    setPage("Engagement Progress");
    setQuestion("Q00");
    setPattern(-1);
  }
  async function notes(group: string, qs: string[], scope = team) {
    if (busy) return;
    setBusy(true);
    try {
      const r = await api<Details>(
        "/ai/score-notes?" + params(scope, year) + "&questions=" + qs.join(","),
        {},
      );
      setScoreNotes((p) => ({ ...p, [`${scope}:${year}:${group}`]: r }));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const previous = scores?.history.find((h) => h.year === year - 1)?.overall;
  const performanceTeam =
    scores?.team_scores.find((t) => t.team_id === team) ??
    scores?.team_scores[0];
  const performanceNote = performanceTeam
    ? scoreNotes[`${performanceTeam.team_id}:${year}:Team Performance`]
    : undefined;
  const questionOrder = [
    ...Array.from(
      { length: 12 },
      (_, i) => `Q${String(i + 1).padStart(2, "0")}`,
    ),
    "Q00",
  ];
  const upNext = questionOrder
    .flatMap((q) =>
      overview.flatMap(({ team: t, analysis: a }) => {
        const next = a.inventory.find(
          (i) =>
            i.questions.includes(q) &&
            i.type !== "Score Difference" &&
            i.primary_representation &&
            !a.states[i.issue_id]?.addressed,
        );
        return next ? [{ team: t, finding: next, question: q }] : [];
      }),
    )
    .filter(
      (x, i, all) =>
        all.findIndex((v) => v.finding.issue_id === x.finding.issue_id) === i,
    )
    .slice(0, 3);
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
          {(["Home", "Score Analysis", "Engagement Progress"] as Page[]).map(
            (p, i) => {
              const Icon = [Home, ChartNoAxesCombined, Activity][i];
              return (
                <button
                  key={p}
                  className={page === p ? "nav-item active" : "nav-item"}
                  onClick={() => {
                    setPage(p);
                    if (p === "Engagement Progress" && team === "all")
                      setTeam(boot?.teams[0].team_id ?? "WH-O01-T01");
                  }}
                >
                  <Icon size={18} />
                  {p}
                  {page === p && <span className="nav-dot" />}
                </button>
              );
            },
          )}
        </nav>
        <div className="sidebar-guide">
          <BookOpen size={20} />
          <strong>
            Better understanding.
            <br />
            Better conversations.
          </strong>
          <p>Make space for what your team has to say.</p>
        </div>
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
          <label className="profile-switch">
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
          </label>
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
        </header>
        <main>
          <div className="page-heading">
            <div>
              <div className="eyebrow">LISTEN. UNDERSTAND. MOVE FORWARD.</div>
              <h1>{page}</h1>
              <p>
                {page === "Engagement Progress"
                  ? "Turn your team’s engagement patterns into meaningful conversations."
                  : page === "Score Analysis"
                    ? "A clearer picture of your employee experience."
                    : "Your teams, their progress, and what comes next."}
              </p>
            </div>
            <div className="filters">
              <label>
                Team
                <div className="select-wrap">
                  <select
                    aria-label="Team"
                    value={team}
                    onChange={(e) => setTeam(e.target.value)}
                  >
                    {page !== "Engagement Progress" &&
                      boot?.profile === "coordinator" && (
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
                      onClick={() => setPage("Score Analysis")}
                    >
                      View team results <ArrowUpRight size={15} />
                    </button>
                  </section>
                  <div className="question-toolbar">
                    <section className="question-selector panel">
                      <div className="section-header">
                        <h3>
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
                              title={q.text}
                              key={q.id}
                              aria-label={`${q.id}: ${q.short}`}
                              aria-pressed={question === q.id}
                              className={`question-chip hierarchy-${q.hierarchy.replaceAll(" ", "-")} ${question === q.id ? "selected" : ""}`}
                              onClick={() => {
                                setQuestion(q.id);
                                setPattern(-1);
                              }}
                            >
                              <span>{q.id}</span>
                              <small>
                                {p.total ? (
                                  <>
                                    {p.done === p.total ? (
                                      <Check size={10} />
                                    ) : null}
                                    {p.qualified_findings}
                                  </>
                                ) : (
                                  "—"
                                )}
                              </small>
                            </button>
                          );
                        })}
                      </div>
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
                  <section className="explore panel">
                    <div className="explore-heading">
                      <div>
                        <div className="section-overline">
                          2 · REVIEW DETECTIONS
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
                      </div>
                    </div>
                    {pattern < 0 ? (
                      <>
                        <div className="question-statement">
                          <span className="question-tag">{question}</span>
                          <div>
                            <small>
                              {meta?.hierarchy === "Individual"
                                ? "Individual Contribution"
                                : meta?.hierarchy}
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
                              {format(scores.questions[question].percentile, 0)}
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
                          <p>{typeDescriptions[active.type]}</p>
                        </div>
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
                        className="return-button"
                        onClick={() => setPattern(-1)}
                      >
                        Return to question
                      </button>
                      <button
                        className="primary-button"
                        disabled={pattern + 1 >= relationshipPatterns.length}
                        onClick={() => setPattern((p) => p + 1)}
                      >
                        Next pattern <ArrowRight size={16} />
                      </button>
                    </div>
                    {active && boot.profile === "coordinator" && (
                      <button
                        className="evidence-button"
                        onClick={openEvidence}
                      >
                        <ChartNoAxesCombined size={14} />
                        View internal statistical evidence
                      </button>
                    )}
                  </section>
                  {active ? (
                    <>
                      <section className="panel details-panel">
                        <div className="section-header">
                          <h3>
                            <span className="step-number">3</span> Detection
                            details
                          </h3>
                          <span className="muted">
                            {teamName} · {year} · {active.questions.join(" / ")}
                          </span>
                        </div>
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
                              disabled={busy}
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
                        <div className="feedback-row">
                          <label htmlFor="feedback">
                            Conversation notes{" "}
                            <small>
                              Optional · shared with authorized managers of this
                              team
                            </small>
                          </label>
                          <textarea
                            id="feedback"
                            value={feedback}
                            onChange={(e) => {
                              setFeedback(e.target.value);
                              setSaved(false);
                            }}
                            placeholder="What did you learn from your team? Keep notes free of employee names and sensitive information."
                            maxLength={4000}
                          />
                          <div className="feedback-actions">
                            <span
                              className={
                                addressed ? "addressed-label" : "muted"
                              }
                            >
                              {addressed ? (
                                <>
                                  <Check size={14} />
                                  Addressed
                                </>
                              ) : (
                                "Addressed means reviewed by a manager, not a proven improvement."
                              )}
                            </span>
                            <div>
                              <button
                                className="text-button"
                                onClick={() => saveStatus()}
                              >
                                {saved ? (
                                  <>
                                    <Check size={14} />
                                    Saved
                                  </>
                                ) : (
                                  "Save notes"
                                )}
                              </button>
                              <button
                                className={
                                  addressed
                                    ? "secondary-button"
                                    : "primary-button"
                                }
                                onClick={() => saveStatus(!addressed)}
                              >
                                <Check size={15} />
                                {addressed
                                  ? "Reopen issue"
                                  : "Mark as addressed"}
                              </button>
                            </div>
                          </div>
                        </div>
                      </section>
                      <section className="panel suggestions-panel">
                        <div className="section-header">
                          <h3>
                            <span className="step-number">4</span> Questions to
                            start a conversation
                          </h3>
                          {generated && (
                            <button
                              className="text-button"
                              disabled={busy}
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
                            Your three suggested questions will appear after you
                            generate this finding’s details.
                          </p>
                        )}
                      </section>
                      <section className="panel chat-panel">
                        <div className="section-header">
                          <h3>
                            <span className="step-number">5</span> Chat with IQ
                            <sup>12</sup>
                          </h3>
                          <span className="assistant-label">
                            <Sparkles size={13} />
                            Team context connected
                          </span>
                        </div>
                        <p className="section-description">
                          Explore this finding, add context, or develop a better
                          follow-up question.
                        </p>
                        <div className="chat-prompts">
                          {[
                            "Help me understand this finding",
                            "What should I ask my team?",
                            "Help me explore our conversation feedback",
                          ].map((t) => (
                            <button key={t} onClick={() => setMessage(t)}>
                              {t}
                              <ArrowUpRight size={12} />
                            </button>
                          ))}
                        </div>
                        {messages.length > 0 && (
                          <div className="chat-history" aria-live="polite">
                            {messages.map((m, i) => (
                              <div
                                key={m.id ?? i}
                                className={`chat-message ${m.role}`}
                              >
                                <span>
                                  {m.role === "user" ? "YOU" : "IQ¹²"}
                                </span>
                                <p>{m.content}</p>
                                <Sources citations={m.citations ?? []} />
                              </div>
                            ))}
                          </div>
                        )}
                        <div className="chat-input">
                          <textarea
                            aria-label="Message IQ12"
                            value={message}
                            onChange={(e) => setMessage(e.target.value)}
                            onKeyDown={(event) => {
                              if (
                                event.key === "Enter" &&
                                !event.shiftKey &&
                                !event.nativeEvent.isComposing &&
                                event.nativeEvent.keyCode !== 229
                              ) {
                                event.preventDefault();
                                if (!event.repeat) void send();
                              }
                            }}
                            aria-describedby="chat-keyboard-hint"
                            placeholder="Ask about this finding or share what you heard…"
                            maxLength={4000}
                          />
                          <button
                            className="primary-button"
                            aria-label="Send message"
                            disabled={busy || !message.trim()}
                            onClick={send}
                          >
                            {busy ? (
                              <LoaderCircle size={17} className="spin" />
                            ) : (
                              <Send size={17} />
                            )}
                          </button>
                        </div>
                        <small id="chat-keyboard-hint">
                          Enter to send · Shift + Enter for a new line
                        </small>
                        <div className="ai-disclaimer">
                          AI supports exploration. Your judgment and your team’s
                          experience guide the next step.
                        </div>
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
                        OVERALL ENGAGEMENT SCORE
                      </span>
                      <div className="score-card-content">
                        <Gauge value={scores.overall} size={145} />
                        <div className="mini-trend">
                          <Trend data={scores} />
                          {previous !== undefined ? (
                            <span>
                              <Gap value={scores.overall - previous} /> since{" "}
                              {year - 1}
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
                        HEALTHCARE INDUSTRY PERCENTILE
                      </span>
                      <div className="hero-percentile">
                        {format(scores.overall_percentile, 0)}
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
                    </section>
                    <section className="panel">
                      <span className="section-overline">
                        EMPLOYEE ENGAGEMENT LEVEL
                      </span>
                      <div className="engagement-levels">
                        {[
                          ["engaged", "Engaged"],
                          ["not_engaged", "Not engaged"],
                          ["actively_disengaged", "Actively disengaged"],
                        ].map(([key, label]) => (
                          <div key={key} className={key}>
                            <span className="level-face">
                              {key === "engaged"
                                ? "◡"
                                : key === "not_engaged"
                                  ? "—"
                                  : "◠"}
                            </span>
                            <strong>
                              {format(
                                (100 * scores.levels[key]) / scores.respondents,
                                0,
                              )}
                              <small>%</small>
                            </strong>
                            <span>{label}</span>
                            <small>{scores.levels[key]} employees</small>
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
                    <div className="table-scroll">
                      <table>
                        <thead>
                          <tr>
                            <th>ITEM / STATEMENT</th>
                            <th>AVERAGE SCORE</th>
                            <th>CHANGE</th>
                            <th>HEALTHCARE PERCENTILE</th>
                            <th>DETAILS</th>
                          </tr>
                        </thead>
                        <tbody>
                          {boot.questions.map((q) => {
                            const score = scores.questions[q.id];
                            const prior = scores.history.find(
                              (h) => h.year === year - 1,
                            )?.questions[q.id];
                            return (
                              <tr key={q.id}>
                                <td>
                                  <span
                                    className={`small-question hierarchy-${q.hierarchy.replaceAll(" ", "-")}`}
                                  >
                                    {q.id}
                                  </span>
                                  <div>
                                    <small>
                                      {q.hierarchy === "Individual"
                                        ? "Individual Contribution"
                                        : q.hierarchy}
                                    </small>
                                    {q.text}
                                  </div>
                                </td>
                                <td>
                                  <strong>{format(score.mean)}</strong>
                                  <span className="mini-score-track">
                                    <i
                                      style={{
                                        width: `${(score.mean / 5) * 100}%`,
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
                                    {format(score.percentile, 0)}
                                    <sup>th</sup>
                                  </span>
                                </td>
                                <td>
                                  <button
                                    className="icon-button"
                                    aria-label={`View ${q.id} details`}
                                    onClick={() => setQuestionModal(q.id)}
                                  >
                                    <ArrowUpRight size={18} />
                                  </button>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </section>
                  <section className="panel score-notes">
                    <div className="section-header">
                      <h3>
                        <Sparkles size={17} /> IQ<sup>12</sup> notes
                      </h3>
                      <span className="muted">
                        Research-grounded context, generated on request
                      </span>
                    </div>
                    <div className="notes-grid">
                      {[
                        "Overall Satisfaction",
                        "Basic Needs",
                        "Individual",
                        "Teamwork",
                        "Growth",
                      ].map((group) => {
                        const note = scoreNotes[`${team}:${year}:${group}`];
                        return (
                          <div key={group}>
                            <h4>
                              {group === "Individual"
                                ? "Individual Contribution"
                                : group}
                            </h4>
                            {note ? (
                              <>
                                <p>{note.what_it_means}</p>
                                <p className="muted">{note.why_it_matters}</p>
                                <Sources citations={note.citations} />
                              </>
                            ) : (
                              <>
                                <p className="quiet-placeholder">
                                  Explore what these scores may mean for your
                                  team.
                                </p>
                                <button
                                  className="text-button"
                                  disabled={busy}
                                  onClick={() =>
                                    notes(
                                      group,
                                      boot.questions
                                        .filter((q) => q.hierarchy === group)
                                        .map((q) => q.id),
                                    )
                                  }
                                >
                                  <Sparkles size={13} />
                                  Generate notes
                                </button>
                              </>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </section>
                  <section className="panel team-performance">
                    <div className="section-header">
                      <div>
                        <h2>Team performance</h2>
                        <p className="section-description">
                          See variation across engagement questions.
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
                          {performanceNote ? (
                            <>
                              <p>{performanceNote.what_it_means}</p>
                              <Sources citations={performanceNote.citations} />
                            </>
                          ) : (
                            <button
                              className="text-button"
                              disabled={busy}
                              onClick={() =>
                                notes(
                                  "Team Performance",
                                  boot.questions.map((q) => q.id),
                                  performanceTeam.team_id,
                                )
                              }
                            >
                              <Sparkles size={13} />
                              Generate team notes
                            </button>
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
                        Good conversations
                        <br />
                        start with understanding.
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
                        Explore engagement progress <ArrowRight size={16} />
                      </button>
                    </div>
                    <div className="welcome-orbit">
                      <Users size={45} />
                      <span>Listen</span>
                      <span>Explore</span>
                      <span>Understand</span>
                    </div>
                  </div>
                  <div className="home-grid">
                    <section className="panel">
                      <div className="section-header">
                        <h3>Your current progress</h3>
                        <span className="muted">{year} survey</span>
                      </div>
                      <div className="team-progress-list">
                        {overview.map(({ team: t, analysis: a }) => (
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
                                goProgress(n.team.team_id);
                                setQuestion(n.question);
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
                      {activity.length ? (
                        activity.map((a, i) => (
                          <button
                            className="activity-row"
                            key={i}
                            onClick={() => {
                              goProgress(a.team_id);
                              setYear(a.year);
                              setQuestion(
                                a.issue_id.split(":").at(-1)?.split("-")[0] ??
                                  "Q00",
                              );
                            }}
                          >
                            <span className="activity-dot" />
                            <div>
                              <strong>
                                {
                                  boot.teams.find(
                                    (t) => t.team_id === a.team_id,
                                  )?.team_name
                                }{" "}
                                · {a.year}
                              </strong>
                              <small>
                                {a.addressed ? "Addressed" : "In progress"} ·{" "}
                                {a.issue_id.split(":")[2]}
                              </small>
                            </div>
                            <ArrowUpRight size={16} />
                          </button>
                        ))
                      ) : (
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
                      </div>
                    </section>
                  </div>
                  <section className="panel">
                    <div className="section-header">
                      <h2>Your results</h2>
                      <div className="segmented">
                        <button
                          className={viewMode === "scores" ? "active" : ""}
                          onClick={() => setViewMode("scores")}
                        >
                          Team scores
                        </button>
                        <button
                          className={
                            viewMode === "relationships" ? "active" : ""
                          }
                          onClick={() => setViewMode("relationships")}
                        >
                          Relationships
                        </button>
                      </div>
                    </div>
                    {viewMode === "scores" ? (
                      <DotPlot data={scores} />
                    ) : (
                      <Heatmap
                        analysis={
                          analysis ?? { correlations: scores.correlations }
                        }
                        questions={boot.questions.map((q) => q.id)}
                      />
                    )}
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
      {evidence && (
        <Modal
          title="Internal statistical evidence"
          close={() => setEvidence(null)}
        >
          <div className="evidence-intro">
            <TypeBadge type={evidence.finding.type} />
            <p>{evidence.benchmark_definition}</p>
            <small>
              Technical diagnostics · active evidence tier α ={" "}
              {evidence.active_alpha}. These exploratory comparisons do not
              establish causation.
            </small>
          </div>
          {Object.entries(evidence.finding.scores).map(
            ([q, s]: [string, any]) => (
              <div className="evidence-card" key={q}>
                <h4>{q} · Score comparison</h4>
                <dl>
                  {[
                    [
                      "Team / benchmark means",
                      `${format(s.team_mean)} / ${format(s.benchmark_mean)}`,
                    ],
                    ["Score gap", format(s.gap)],
                    [
                      "Team / benchmark sample sizes",
                      `${s.team_n} / ${s.benchmark_n}`,
                    ],
                    [
                      "Sample variances",
                      `${format(s.team_variance, 4)} / ${format(s.benchmark_variance, 4)}`,
                    ],
                    ["Welch t statistic", format(s.t_statistic, 5)],
                    ["Degrees of freedom", format(s.df, 3)],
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
                          ? v.toPrecision(6)
                          : String(v ?? "Not evaluable")}
                      </dd>
                    </div>
                  ))}
              </dl>
              {evidence.finding.type.startsWith("Connected") && (
                <small>
                  Qualification: every included question has the specified score
                  direction, and every team correlation is strictly greater than
                  0.70. No Fisher qualification.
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
  useEffect(() => {
    const f = (e: KeyboardEvent) => {
      if (e.key === "Escape") close();
    };
    document.addEventListener("keydown", f);
    return () => document.removeEventListener("keydown", f);
  }, [close]);
  return (
    <div className="modal-overlay" onClick={close}>
      <section
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-heading">
          <h2>{title}</h2>
          <button
            aria-label="Close dialog"
            className="icon-button"
            onClick={close}
          >
            <X size={19} />
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}
function DotPlot({ data }: { data: ScoreSummary }) {
  const colors = [
    "#778865",
    "#b09b68",
    "#8e9da3",
    "#b88c80",
    "#8b7e9f",
    "#6b9692",
    "#a2a66a",
    "#8f9581",
    "#b9a18d",
    "#7f91aa",
    "#a2ac91",
  ];
  return (
    <div className="dotplot">
      <div className="dotplot-legend">
        {data.team_scores.map((t, i) => (
          <span key={t.team_id}>
            <i style={{ background: colors[i % colors.length] }} />
            {t.team_name}
          </span>
        ))}
        {data.organization_means && (
          <span>
            <i style={{ background: "#ac8171" }} />
            Organization mean △
          </span>
        )}
      </div>
      <svg
        viewBox="0 0 900 365"
        role="img"
        aria-label="Question scores by team on a one-to-five scale"
      >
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
            {data.team_scores.map((t, j) => (
              <circle
                key={t.team_id}
                cx={80 + (t.means[q] - 1) * 190}
                cy={23 + i * 25}
                r="4"
                fill={colors[j % colors.length]}
                opacity=".85"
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
function Heatmap({
  analysis,
  questions,
}: {
  analysis: Pick<Analysis, "correlations">;
  questions: string[];
}) {
  return (
    <div className="heatmap-scroll">
      <div
        className="heatmap"
        style={{ gridTemplateColumns: `35px repeat(13,minmax(25px,1fr))` }}
      >
        <span />
        {questions.map((q) => (
          <small key={q}>{q}</small>
        ))}
        {questions.map((q, i) => (
          <React.Fragment key={q}>
            <small>{q}</small>
            {analysis.correlations[i].map((r, j) => (
              <div
                key={j}
                title={`${q} / ${questions[j]}: ${r === null ? "Not evaluable" : format(r, 3)}`}
                style={{
                  background: `rgba(${(r ?? 0) < 0 ? "167,111,91" : "102,126,83"},${Math.abs(r ?? 0) * 0.75 + 0.08})`,
                }}
              >
                {r === null ? "—" : format(r, 1)}
              </div>
            ))}
          </React.Fragment>
        ))}
      </div>
      <small className="muted">
        Pearson correlations · association does not establish causation
      </small>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);

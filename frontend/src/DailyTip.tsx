import { useCallback, useEffect, useRef, useState } from "react";
import { BookOpen, RefreshCw } from "lucide-react";
import { api } from "./api";

type Tip = { date: string; timezone: string; status: "ready" | "generating" | "failed";
  tip: string | null; error: string | null; retry_at: string | null; next_refresh_at: string };

/** Application-scoped hook: no team/year/page dependencies and no browser tip cache. */
export function useDailyTip(enabled: boolean) {
  const [tip, setTip] = useState<Tip | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [retryReady, setRetryReady] = useState(true);
  const inFlight = useRef(false);
  const load = useCallback(async (retry = false) => {
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    setError("");
    try { setTip(await api<Tip>(`/daily-tip${retry ? "?retry=true" : ""}`, {})); }
    catch { setError("Tip of the Day is temporarily unavailable. Please try again."); }
    finally { inFlight.current = false; setBusy(false); }
  }, []);
  useEffect(() => { if (enabled) void load(); }, [enabled, load]);
  useEffect(() => {
    if (!tip) return;
    const refresh = new Date(tip.next_refresh_at).getTime() - Date.now();
    // Poll only another worker's in-progress generation; this never retries failure.
    const timer = window.setTimeout(() => void load(),
      tip.status === "generating" ? Math.min(3000, Math.max(100, refresh)) : Math.max(100, refresh));
    return () => window.clearTimeout(timer);
  }, [tip, load]);
  useEffect(() => {
    const wait = tip?.retry_at ? new Date(tip.retry_at).getTime() - Date.now() : 0;
    setRetryReady(wait <= 0);
    if (wait <= 0) return;
    const timer = window.setTimeout(() => setRetryReady(true), wait);
    return () => window.clearTimeout(timer);
  }, [tip]);
  return { tip, busy, error, retryReady, retry: () => void load(true) };
}

export function DailyTip({ state }: { state: ReturnType<typeof useDailyTip> }) {
  const { tip, busy, error, retryReady, retry } = state;
  const [expanded, setExpanded] = useState(false);
  useEffect(() => setExpanded(false), [tip?.date]);
  const failed = Boolean(error) || tip?.status === "failed";
  return <section className="daily-tip" aria-label="Tip of the Day">
    <BookOpen size={20} aria-hidden="true" />
    <strong>Tip of the Day</strong>
    <p role="status" className={tip?.status === "ready" && !expanded ? "daily-tip-preview" : undefined}>{busy ? "Preparing today’s tip…" : failed ? error || tip?.error
      : !tip || tip.status === "generating" ? "Preparing today’s tip…" : tip.tip}</p>
    {!failed && tip?.status === "ready" && (tip.tip?.length ?? 0) > 155 &&
      <button className="text-button" type="button" aria-expanded={expanded}
        onClick={() => setExpanded(value => !value)}>{expanded ? "Show less" : "Read full tip"}</button>}
    {failed && <button className="text-button" onClick={retry} disabled={busy || !retryReady}>
      <RefreshCw size={12} aria-hidden="true" />{retryReady ? "Try again" : "Retry available shortly"}
    </button>}
  </section>;
}

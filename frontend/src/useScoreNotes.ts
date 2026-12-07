import {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {api, params, APIError} from './api';
import {hierarchyLabel} from './presentation';
import type {Details} from './types';

type Status = {loading: boolean; error: string; waiting?: boolean};
const MAX_BUSY_WAIT_MS = 120_000;
type Question = {id: string; hierarchy: string};

/** Entering Score Analysis requests all categories; the existing backend owns
 * persistent evidence-aware caching and real GWU generation. Serialize requests
 * because that service deliberately permits only one generation at a time. */
export function useScoreNotes({enabled, profile, team, year, questions}: {
  enabled: boolean; profile: string; team: string; year: number; questions: Question[];
}) {
  const groups = useMemo(() => {
    const result = new Map<string, string[]>();
    for (const q of questions) {
      const group = hierarchyLabel(q.hierarchy);
      const ids = result.get(group) ?? [];
      if (!ids.includes(q.id)) ids.push(q.id);
      result.set(group, ids);
    }
    return result;
  }, [questions]);
  const scope = `${profile}:${team}:${year}`;
  const active = useRef('');
  active.current = enabled ? scope : '';
  useEffect(() => {
    active.current = enabled ? scope : '';
    return () => {active.current = '';};
  }, [enabled, scope]);
  const queue = useRef<Promise<void>>(Promise.resolve());
  const pending = useRef(new Map<string, Promise<void>>());
  const [saved, setSaved] = useState<Record<string, Details>>({});
  const [states, setStates] = useState<Record<string, Status>>({});
  const generate = useCallback((group: string, refresh = false, selectedTeam = team) => {
    const ids = group === "Team Performance" ? questions.map(q=>q.id) : groups.get(group);
    if (!ids?.length || active.current !== scope) return Promise.resolve();
    const key = `${profile}:${selectedTeam}:${year}:${group}`;
    // A request queued from All Teams can be canceled when the filter changes
    // to that same team; it must not block the new scope's request.
    const flightKey = `${scope}:${key}`;
    const existing = pending.current.get(flightKey);
    if (existing) return existing;
    setStates(p => ({...p, [key]: {loading: true, error: ''}}));
    const task = queue.current.then(async () => {
      let deadline: number | null = null;
      for (;;) {
        // Discard queued/busy work when the manager leaves or changes filters.
        // Already-running results remain under their original scoped key.
        if (active.current !== scope) {
          setStates(p => ({...p, [key]: {loading: false, error: ''}}));
          return;
        }
        if (deadline !== null && performance.now() >= deadline) {
          setStates(p => ({...p, [key]: {loading: false,
            error: 'The AI service is still busy. Please try again in a moment.'}}));
          return;
        }
        try {
          const result = await api<Details>('/ai/score-notes?' + params(selectedTeam, year) +
            '&questions=' + ids.join(','), {refresh});
          setSaved(p => ({...p, [key]: result}));
          setStates(p => ({...p, [key]: {loading: false, error: ''}}));
          return;
        } catch (error) {
          // This exact code means the local lock rejected admission BEFORE any
          // GWU call. Do not repeat provider failures, rate limits or timeouts.
          if (error instanceof APIError && error.status === 409 && error.code === 'ai_busy') {
            deadline ??= performance.now() + MAX_BUSY_WAIT_MS;
            setStates(p => ({...p, [key]: {loading: true, waiting: true, error: ''}}));
            await new Promise<void>(resolve => setTimeout(resolve,
              Math.min(error.retryAfter * 1000, Math.max(0, deadline! - performance.now()))));
            continue;
          }
          setStates(p => ({...p, [key]: {loading: false, error: (error as Error).message}}));
          return;
        }
      }
    });
    pending.current.set(flightKey, task);
    queue.current = task;
    void task.then(() => pending.current.delete(flightKey));
    return task;
  }, [groups, profile, scope, team, year, questions]);
  useEffect(() => {
    if (enabled) for (const group of groups.keys()) void generate(group);
    // Re-entering checks the backend cache against current notes/evidence. A
    // failed category is retried only explicitly or on a later page visit.
  }, [enabled, generate, groups]);
  return {
    values: Object.fromEntries([...groups.keys()].map(g => [g, saved[`${scope}:${g}`]])),
    status: Object.fromEntries([...groups.keys()].map(g => [g, states[`${scope}:${g}`]])),
    generate,
    forTeam: (selectedTeam: string, group: string) => saved[`${profile}:${selectedTeam}:${year}:${group}`],
    statusForTeam: (selectedTeam: string, group: string) => states[`${profile}:${selectedTeam}:${year}:${group}`],
  };
}

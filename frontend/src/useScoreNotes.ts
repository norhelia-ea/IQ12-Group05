import {useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {api, params} from './api';
import {hierarchyLabel} from './presentation';
import type {Details} from './types';

type Status = {loading: boolean; error: string};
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
  const queue = useRef<Promise<void>>(Promise.resolve());
  const pending = useRef(new Map<string, Promise<void>>());
  const [saved, setSaved] = useState<Record<string, Details>>({});
  const [states, setStates] = useState<Record<string, Status>>({});
  const generate = useCallback((group: string, refresh = false, selectedTeam = team) => {
    const ids = group === "Team Performance" ? [...groups.values()].flat() : groups.get(group);
    if (!ids?.length || active.current !== scope) return Promise.resolve();
    const key = `${profile}:${selectedTeam}:${year}:${group}`;
    const existing = pending.current.get(key);
    if (existing) return existing;
    setStates(p => ({...p, [key]: {loading: true, error: ''}}));
    const task = queue.current.then(async () => {
      // A changed page/filter cancels queued work, not already-running requests.
      // A late result is stored only under its original profile/team/year key.
      if (active.current !== scope) {
        setStates(p => ({...p, [key]: {loading: false, error: ''}}));
        return;
      }
      try {
        const result = await api<Details>('/ai/score-notes?' + params(selectedTeam, year) +
          '&questions=' + ids.join(','), {refresh});
        setSaved(p => ({...p, [key]: result}));
        setStates(p => ({...p, [key]: {loading: false, error: ''}}));
      } catch (error) {
        setStates(p => ({...p, [key]: {loading: false, error: (error as Error).message}}));
      }
    });
    pending.current.set(key, task);
    queue.current = task;
    void task.then(() => pending.current.delete(key));
    return task;
  }, [groups, profile, scope, team, year]);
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

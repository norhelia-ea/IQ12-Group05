import { useEffect, useRef, useState } from "react";
import { api, params, APIError } from "./api";
import type { AISnapshot, Details, NotesResponse } from "./types";

type View = NotesResponse & {
  details?: Details;
  historical?: AISnapshot;
  loading: boolean;
  generating: boolean;
  waiting: boolean;
  saving: boolean;
  draft: string;
  saved: boolean;
  error: string;
  notice: string;
  previousOnly: boolean;
};
const empty = (): View => ({
  notes: [],
  preserved_feedback: null,
  loading: false,
  generating: false,
  waiting: false,
  saving: false,
  draft: "",
  saved: false,
  error: "",
  notice: "",
  previousOnly: false,
});

/** All state is finding-scoped. A late response cannot populate another view. */
export function useDetectionAI(team: string, year: number, findingId?: string) {
  const MAX_BUSY_WAIT_MS = 120_000;
  const [views, setViews] = useState<Record<string, View>>({});
  const flights = useRef(new Map<string, Promise<void>>());
  const generationFlights = useRef(new Set<string>());
  const saveFlights = useRef(new Set<string>());
  const pendingNotes = useRef(
    new Map<string, { text: string; note_id: string }>(),
  );
  const key = findingId ?? "";
  const view = views[key] ?? empty();
  const update = (id: string, patch: Partial<View>) =>
    setViews((p) => ({ ...p, [id]: { ...(p[id] ?? empty()), ...patch } }));
  const query = params(team, year, findingId);
  const currentScope = useRef(query);
  currentScope.current = query;

  async function loadView(id: string, scope: string) {
    const [saved, cached] = await Promise.all([
      api<NotesResponse>("/notes?" + scope),
      api<{
        available: boolean;
        details: Details | null;
        previous_details?: Details | null;
      }>("/ai/details/cached?" + scope),
    ]);
    update(id, {
      ...saved,
      details: cached.details ?? cached.previous_details ?? undefined,
      loading: false,
      previousOnly: !cached.available,
    });
    return cached.available;
  }

  async function generateFor(id: string, scope: string, refresh: boolean) {
    if (generationFlights.current.has(id)) return;
    generationFlights.current.add(id);
    update(id, { generating: true, waiting: false, error: "" });
    try {
      const deadline = performance.now() + MAX_BUSY_WAIT_MS;
      let details: Details;
      for (;;) {
        if (currentScope.current !== scope) return;
        try {
          details = await api<Details>("/ai/details?" + scope, { refresh });
          break;
        } catch (e) {
          if (!(e instanceof APIError) || e.code !== "ai_busy") throw e;
          const delay = e.retryAfter * 1000;
          if (performance.now() + delay >= deadline) {
            throw new Error("IQ12 is still preparing another AI request. Please try again shortly.");
          }
          update(id, { waiting: true });
          await new Promise<void>(resolve => window.setTimeout(resolve, delay));
        }
      }
      if (currentScope.current !== scope) return;
      update(id, { details, historical: undefined, previousOnly: false });
      const saved = await api<NotesResponse>("/notes?" + scope);
      update(id, saved);
    } catch (e) {
      update(id, { error: (e as Error).message });
    } finally {
      generationFlights.current.delete(id);
      update(id, { generating: false, waiting: false });
    }
  }

  useEffect(() => {
    if (!findingId) return;
    const id = findingId;
    // StrictMode, re-entry, and multiple question views reuse an in-flight open.
    if (flights.current.has(id)) return;
    const work = (async () => {
      update(id, { loading: true, error: "", historical: undefined });
      try {
        const available=await loadView(id,query);
        if (!available) await generateFor(id, query, false);
      } catch (e) {
        update(id, { error: (e as Error).message, loading: false });
      }
    })();
    flights.current.set(id, work);
    void work.finally(() => flights.current.delete(id));
    // This hook intentionally keys lifecycle only on canonical scope/identity.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [findingId, team, year]);

  const blocked = view.loading || view.generating || view.saving;
  async function saveNote() {
    if (
      !findingId ||
      blocked ||
      saveFlights.current.has(findingId) ||
      !view.draft.trim()
    )
      return;
    const id = findingId;
    saveFlights.current.add(id);
    const prior = pendingNotes.current.get(id);
    const request =
      prior?.text === view.draft
        ? prior
        : { text: view.draft, note_id: crypto.randomUUID() };
    pendingNotes.current.set(id, request);
    update(id, { saving: true, error: "", saved: false });
    try {
      const saved = await api<NotesResponse>("/notes?" + query, request);
      pendingNotes.current.delete(id);
      update(id, { ...saved, draft: "", saved: true }); // Durable save is visible before AI.
      await generateFor(id, query, true);
    } catch (e) {
      update(id, { error: (e as Error).message });
    } finally {
      saveFlights.current.delete(id);
      update(id, { saving: false });
    }
  }
  async function deleteNote(noteId: string) {
    if (!findingId || blocked) return;
    const id = findingId;
    update(id, { loading: true, error: "", saved: false });
    try {
      const saved = await api<NotesResponse>(
        `/notes/${encodeURIComponent(noteId)}?${query}`, undefined, "DELETE",
      );
      if (currentScope.current === query) update(id, saved);
    } catch (e) {
      if (currentScope.current === query) update(id, { error: (e as Error).message });
    } finally {
      update(id, { loading: false });
    }
  }
  async function restore(snapshotId: string) {
    if (!findingId || blocked) return;
    // Restoring history must not erase a failed current regeneration/retry state.
    update(findingId, { loading: true });
    try {
      const historical = await api<AISnapshot>(
        `/ai/snapshots/${encodeURIComponent(snapshotId)}?${query}`,
      );
      update(findingId, { historical, notice: historical.context_notice ?? "" });
    } catch (e) {
      update(findingId, { error: (e as Error).message });
    } finally {
      update(findingId, { loading: false });
    }
  }
  const pending =
    !!view.details &&
    (view.previousOnly ||
      (!!view.details.note_ids &&
        JSON.stringify(view.details.note_ids) !==
          JSON.stringify(view.notes.map((n) => n.note_id))));
  return {
    ...view,
    blocked,
    pending,
    displayed: view.historical?.details ?? view.details,
    setDraft: (draft: string) => update(key, { draft, saved: false }),
    saveNote,
    deleteNote,
    restore,
    current: () => update(key, { historical: undefined }),
    clearNotice: () => update(key, { notice: "" }),
    reload: async () => {
      if (!findingId) return;
      update(findingId,{loading:true});
      try {
        const available=await loadView(findingId,query);
        if(!available) await generateFor(findingId,query,false);
      }
      catch(e){ update(findingId,{error:(e as Error).message,loading:false}); }
    },
    generate: (refresh = true) =>
      findingId && !blocked
        ? generateFor(findingId, query, refresh)
        : Promise.resolve(),
  };
}

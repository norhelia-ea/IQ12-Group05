export type Team = { team_id: string; team_name: string; enabled?: boolean };
export type Question = {
  id: string;
  text: string;
  short: string;
  hierarchy: string;
};
export type Bootstrap = {
  organization: string;
  profile: string;
  role: string;
  teams: Team[];
  years: number[];
  questions: Question[];
  knowledge_ready: boolean;
};
export type Score = {
  mean: number;
  benchmark_mean: number;
  gap: number;
  std: number;
  n: number;
  percentile: number;
  distribution: number[];
};
export type ScoreSummary = {
  correlations: (number | null)[][];
  organization_means?: Record<string, number>;
  team_id: string;
  year: number;
  respondents: number;
  overall: number;
  overall_percentile: number;
  levels: Record<string, number>;
  questions: Record<string, Score>;
  history: {
    year: number;
    overall_percentile: number;
    levels: Record<string, number>;
    overall: number;
    questions: Record<string, number>;
    benchmark: Record<string, number>;
  }[];
  percentile_definition: string;
  team_scores: {
    team_id: string;
    team_name: string;
    overall: number;
    means: Record<string, number>;
  }[];
};
export type Finding = {
  id: string;
  type: string;
  questions: string[];
  issue_id: string | null;
  progress_id: string | null;
  displayed: boolean;
  counts_toward_progress: boolean;
  suppression_reason: string | null;
  represented_by_ids: string[];
  covered_by_displayed_relationship_ids: string[];
  primary_representation: boolean;
  edges: {
    a: string;
    b: string;
    team_r: number;
    benchmark_r: number;
    difference: number;
  }[];
  scores: Record<
    string,
    {
      team_mean: number;
      benchmark_mean: number;
      gap: number;
      team_n: number;
      benchmark_n: number;
    }
  >;
};
export type Progress = {
  total: number;
  done: number;
  questions: Record<
    string,
    { total: number; done: number; qualified_findings: number }
  >;
};
export type Analysis = {
  team_id: string;
  year: number;
  inventory: Finding[];
  progress: Progress;
  states: Record<string, { addressed: number; feedback: string }>;
  legacy_records: {
    issue_id: string;
    record_kind: string;
    addressed: number;
    feedback: string;
    updated_at?: string;
    updated_by?: string;
    created_at?: string;
    actor?: string;
  }[];
  correlations: (number | null)[][];
  benchmark_definition: string;
};
export type Citation = {
  id: string;
  title: string;
  page: number;
  source_id: string;
  excerpt?: string;
};
export type Details = {
  what_it_means: string;
  why_it_matters: string;
  potential_impact: string;
  questions: string[];
  citations: Citation[];
  cached: boolean;
  model: string;
  snapshot_id?: string;
  note_ids?: string[];
};
export type SavedNote = {
  note_id: string;
  text: string;
  saved_at: string;
  saved_by: string;
  snapshot_id: string | null;
};
export type NotesResponse = {
  notes: SavedNote[];
  preserved_feedback: {
    feedback: string;
    updated_at?: string;
    updated_by?: string;
  } | null;
};
export type AISnapshot = {
  snapshot_id: string;
  created_at: string;
  note_ids: string[];
  policy_version: string;
  prompt_version: string;
  corpus_fingerprint: string;
  details: Details;
  context_notice?: string | null;
};
export type Message = {
  id?: number;
  role: string;
  content: string;
  citations?: Citation[];
};

// Canonical v2 contracts. API DTOs above carry the same scope via request URLs.
export type DetectionIdentityV2 = {
  team_id: string;
  year: number;
  type:
    | "Score Difference"
    | "Connected Strength"
    | "Connected Weakness"
    | "Unique Relationship";
  questions: string[];
};
export type DetectionPresentationV2 = {
  identity: DetectionIdentityV2;
  displayed: boolean;
  suppression_reason:
    "contained_connected_pair" | "connected_precedence" | null;
  represented_by_ids: string[];
  covered_by_displayed_relationship_ids: string[];
  counts_toward_progress: boolean;
  progress_id: string | null;
};
export type SavedNoteV2 = {
  note_id: string;
  identity: DetectionIdentityV2;
  saved_at: string;
  saved_by: string;
  text: string;
};
export type AIGenerationSnapshotV2 = {
  snapshot_id: string;
  identity: DetectionIdentityV2;
  created_at: string;
  note_ids: string[];
  policy_version: string;
  prompt_version: string;
  corpus_fingerprint: string;
  payload_json: string;
};

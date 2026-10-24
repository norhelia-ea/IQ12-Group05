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
  issue_id: string;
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
};
export type Message = { id?: number; role: string; content: string; citations?: Citation[] };

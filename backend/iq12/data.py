from functools import lru_cache
import pandas as pd
import numpy as np
from .config import ROOT, QUESTIONS, WORDING, SHORT, HIERARCHY, WILLOWMERE_DIR
from .analytics import analyze, percentile, correlation_matrix


class DataRepository:
    # Canonical label for the existing UI's healthcare / pooled-response comparison.
    benchmark_label = "Healthcare benchmark (pooled employee responses)"

    def __init__(self):
        self.tables = {}
        for kind in ["willowmere", "benchmark"]:
            folder = WILLOWMERE_DIR if kind == "willowmere" else ROOT / "data_generation" / kind / "outputs"
            tables = {name: pd.read_csv(folder / f"{name}.csv") for name in ["organizations", "teams", "questions", "synthetic_engagement"]}
            from data_generation.generator import validate
            validate(tables, kind)
            self.tables[kind] = tables
        self.survey = self.tables["willowmere"]["synthetic_engagement"]
        self.benchmark = self.tables["benchmark"]["synthetic_engagement"]
        assert not set(self.survey.respondent_id) & set(self.benchmark.respondent_id)
        assert not set(self.survey.team_id) & set(self.benchmark.team_id)
        assert not set(self.survey.organization_id) & set(self.benchmark.organization_id)
        self.teams = self.tables["willowmere"]["teams"].to_dict("records")

    def selected(self, team_id, year):
        data = self.survey[self.survey.survey_year == year]
        return data if team_id == "all" else data[data.team_id == team_id]

    @lru_cache(maxsize=5)
    def benchmark_year(self, year):
        return self.benchmark[self.benchmark.survey_year == year]

    @lru_cache(maxsize=55)
    def analysis(self, team_id, year):
        return analyze(self.selected(team_id, year), self.benchmark_year(year), team_id, year)

    def question_metadata(self):
        return [{"id": q, "text": WORDING[i], "short": SHORT[i], "hierarchy": "Individual Contribution" if HIERARCHY[i] == "Individual" else HIERARCHY[i]} for i,q in enumerate(QUESTIONS)]

    def score_summary(self, team_id, year):
        frame = self.selected(team_id, year)
        benchmark = self.benchmark_year(year)
        if team_id == "all":
            refs = benchmark.groupby("organization_id")[QUESTIONS].mean()
        else:
            role = next(t["team_name"] for t in self.teams if t["team_id"] == team_id)
            ids = self.tables["benchmark"]["teams"].query("team_name == @role").team_id
            refs = benchmark[benchmark.team_id.isin(ids)].groupby("team_id")[QUESTIONS].mean()
        questions = {}
        for q in QUESTIONS:
            mean = float(frame[q].mean())
            questions[q] = {"mean": mean, "benchmark_mean": float(benchmark[q].mean()),
                            "gap": mean-float(benchmark[q].mean()), "std": float(frame[q].std()), "n": len(frame),
                            "percentile": percentile(mean, refs[q]),
                            "distribution": [int((frame[q] == i).sum()) for i in range(1,6)]}
        individual = frame[QUESTIONS[1:]].mean(axis=1)
        mean = float(individual.mean())
        historical = []
        for y in range(2022, 2027):
            f = self.selected(team_id,y)
            b = self.benchmark_year(y)
            role = next((t["team_name"] for t in self.teams if t["team_id"] == team_id), None)
            if team_id == "all":
                historical_refs = b.groupby("organization_id")[QUESTIONS].mean()
            else:
                role_ids = self.tables["benchmark"]["teams"].query("team_name == @role").team_id
                historical_refs = b[b.team_id.isin(role_ids)].groupby("team_id")[QUESTIONS].mean()
            employee_scores = f[QUESTIONS[1:]].mean(axis=1)
            historical.append({"respondents":len(f),"overall_percentile": percentile(float(employee_scores.mean()), historical_refs[QUESTIONS[1:]].mean(axis=1)),
                               "levels": {"engaged": int((employee_scores>=4).sum()), "not_engaged": int(((employee_scores>=3)&(employee_scores<4)).sum()), "actively_disengaged": int((employee_scores<3).sum())},
                               "year": y, "overall": float(f[QUESTIONS[1:]].mean().mean()),
                               "questions": {q: float(f[q].mean()) for q in QUESTIONS},
                               "benchmark": {q: float(b[q].mean()) for q in QUESTIONS}})
        correlations=correlation_matrix(frame[QUESTIONS].to_numpy(dtype=float))
        organization=self.selected("all",year)
        return {"team_id": team_id, "year": year, "respondents": len(frame), "overall": mean,
                "correlations":[[float(v) if np.isfinite(v) else None for v in row] for row in correlations],
                "organization_means":{q:float(organization[q].mean()) for q in QUESTIONS},
                "overall_percentile": percentile(mean, refs[QUESTIONS[1:]].mean(axis=1)),
                "levels": {"engaged": int((individual >= 4).sum()), "not_engaged": int(((individual>=3)&(individual<4)).sum()), "actively_disengaged": int((individual<3).sum())},
                "questions": questions, "history": historical,
                "percentile_definition": "Midrank percentile among 20 equally weighted organizations" if team_id == "all" else "Midrank percentile among 20 role-matched teams (one per organization)",
                "team_scores": [{"team_id": t["team_id"], "team_name": t["team_name"], "overall":float(self.selected(t["team_id"],year)[QUESTIONS[1:]].mean(axis=1).mean()), "means": {q: float(self.selected(t["team_id"],year)[q].mean()) for q in QUESTIONS}} for t in self.teams]}

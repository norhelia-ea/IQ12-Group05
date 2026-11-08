"""Read-only sensitivity analysis using privately loaded, unchanged IQ12 algorithms.

Never changes the production module globals, active repository paths or policy.
Generation lives in a separate module and does not import this evaluator.
"""
import importlib.util
from itertools import combinations
from types import SimpleNamespace

import numpy as np
import pandas as pd

from iq12 import analytics
from iq12.config import QUESTIONS
from iq12.data import DataRepository
from data_generation.generator import validate
from data_generation.varied_correlations import load_tables

THRESHOLDS = (.70, .725, .75)
TYPE_KEYS = {"Score Difference":"score_difference", "Unique Relationship":"unique_relationship",
             "Connected Strength":"connected_strength", "Connected Weakness":"connected_weakness"}
BIN_LABELS = ["r < 0.40", "0.40 <= r < 0.50", "0.50 <= r < 0.60", "0.60 <= r < 0.70",
              "0.70 <= r < 0.75", "0.75 <= r < 0.80", "0.80 <= r <= 0.85", "r > 0.85"]


def scenario_engine(threshold):
    if threshold not in THRESHOLDS:
        raise ValueError("Only the three approved hypothetical scenarios are supported")
    if threshold == .75:
        return analytics
    spec = importlib.util.spec_from_file_location(f"iq12._candidate_scenario_{str(threshold).replace('.', '_')}", analytics.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    policy = {**analytics.QUALIFICATION_POLICY.model_dump(), "connected_r_min_exclusive":threshold,
              "scenario_only":True}
    module.QUALIFICATION_POLICY = SimpleNamespace(**policy, model_dump=lambda:dict(policy))
    return module


class CandidateRepository(DataRepository):
    """Explicit, process-local loader; ordinary DataRepository still loads baseline."""
    def __init__(self, folder):
        super().__init__()
        candidate = load_tables(folder)
        validate(candidate, "willowmere")
        for name in ("organizations", "teams", "questions"):
            pd.testing.assert_frame_equal(candidate[name], self.tables["willowmere"][name])
        self.tables["willowmere"] = candidate
        self.survey = candidate["synthetic_engagement"]
        self.teams = candidate["teams"].to_dict("records")


def summarize_inventory(items):
    result = {}
    for label, key in TYPE_KEYS.items():
        for scope, selected in (("raw", items), ("displayed", [i for i in items if i["displayed"]])):
            typed = [i for i in selected if i["type"] == label]
            result[f"{scope}_{key}"] = len(typed)
            if label.startswith("Connected"):
                for size in (2, 3):
                    result[f"{scope}_{key}_{'pairs' if size == 2 else 'trios'}"] = sum(len(i["questions"]) == size for i in typed)
    retained = [i for i in items if i["displayed"]]
    result.update(raw_total=len(items), retained_total=len(retained),
                  two_node_detections=sum(len(i["questions"]) == 2 for i in retained),
                  three_node_detections=sum(len(i["questions"]) == 3 for i in retained),
                  distinct_progress_items=len({i["progress_id"] for i in items if i["counts_toward_progress"]}),
                  zero_relationship_questions=sum(not any(i["type"] != "Score Difference" and q in i["questions"] for i in retained) for q in QUESTIONS))
    assert len({i["id"] for i in retained}) == len(retained)
    assert result["retained_total"] == sum(result[f"displayed_{k}"] for k in TYPE_KEYS.values())
    assert result["retained_total"] == result["displayed_score_difference"] + result["two_node_detections"] + result["three_node_detections"]
    return result


def analyze_dataset(label, tables, benchmark, thresholds=THRESHOLDS):
    rows, findings, trios = [], [], []
    survey = tables["synthetic_engagement"]
    for threshold in thresholds:
        engine = scenario_engine(threshold)
        for team in tables["teams"].to_dict("records"):
            for year in range(2022, 2027):
                frame = survey[(survey.team_id == team["team_id"]) & (survey.survey_year == year)]
                reference = benchmark[benchmark.survey_year == year]
                result = engine.analyze(frame, reference, team["team_id"], year)
                context = {"dataset":label, "threshold_exclusive":threshold, "team_id":team["team_id"],
                           "team":team["team_name"], "year":year}
                rows.append({**context, **summarize_inventory(result["inventory"])})
                for item in result["inventory"]:
                    findings.append({**context, **item})
                    if item["displayed"] and len(item["questions"]) == 3:
                        trios.append({**context, "type":item["type"], "questions":" / ".join(item["questions"]),
                                      "minimum_r":min(e["team_r"] for e in item["edges"]),
                                      "maximum_welch_p":max(s["p_value"] for s in item["scores"].values())})
    return pd.DataFrame(rows), findings, pd.DataFrame(trios)


def correlation_rows(label, tables):
    survey = tables["synthetic_engagement"]
    rows = []
    def append(frame, scope, team, year):
        matrix = analytics.correlation_matrix(frame[QUESTIONS].to_numpy(dtype=float))
        for a, b in combinations(range(13), 2):
            rows.append({"dataset":label, "scope":scope, "team_id":team, "year":year,
                         "a":QUESTIONS[a], "b":QUESTIONS[b], "r":float(matrix[a,b]), "respondents":len(frame)})
    for team in tables["teams"].team_id:
        for year in range(2022, 2027):
            append(survey[(survey.team_id == team) & (survey.survey_year == year)], "team_year", team, year)
    for year in range(2022, 2027):
        append(survey[survey.survey_year == year], "pooled_organization_year_diagnostic", "all", year)
    append(survey, "pooled_all_waves_diagnostic", "all", "2022-2026")
    return pd.DataFrame(rows)


def distribution(values):
    values = np.asarray(values, dtype=float)
    finite = values[np.isfinite(values)]
    masks = [finite < .4, (finite >= .4) & (finite < .5), (finite >= .5) & (finite < .6),
             (finite >= .6) & (finite < .7), (finite >= .7) & (finite < .75),
             (finite >= .75) & (finite < .8), (finite >= .8) & (finite <= .85), finite > .85]
    counts = [int(mask.sum()) for mask in masks]
    assert sum(counts) == len(finite)
    return {"n":len(finite), "not_evaluable":int(len(values)-len(finite)),
            "minimum":float(finite.min()), "median":float(np.median(finite)), "mean":float(finite.mean()),
            "maximum":float(finite.max()), "std_population":float(finite.std(ddof=0)),
            "negative_count":int((finite < 0).sum()),
            "negative_percent":float(100*(finite < 0).mean()),
            "percent_070_to_080":float(100*((finite >= .7) & (finite < .8)).mean()),
            "percent_040_to_085":float(100*((finite >= .4) & (finite <= .85)).mean()),
            "bins":dict(zip(BIN_LABELS, counts))}


def aggregate(rows, groups):
    metrics = [c for c in rows if c not in {"dataset", "threshold_exclusive", "team_id", "team", "year"}]
    return rows.groupby(groups, as_index=False)[metrics].sum()


def descriptive_tables(label, tables):
    """Descriptive means/categories, including expected composite-category changes."""
    survey = tables["synthetic_engagement"]
    questions, levels = [], []
    for team in [*tables["teams"].team_id, "all"]:
        for year in range(2022, 2027):
            frame = survey[(survey.survey_year == year) & ((survey.team_id == team) if team != "all" else True)]
            context = {"dataset":label, "team_id":team, "year":year, "respondents":len(frame)}
            for q in QUESTIONS:
                questions.append({**context, "question":q, "mean":float(frame[q].mean()),
                                  "std":float(frame[q].std(ddof=1)),
                                  **{f"category_{k}":int((frame[q] == k).sum()) for k in range(1,6)}})
            composite = frame[QUESTIONS[1:]].mean(axis=1)
            levels.append({**context, "q01_q12_mean":float(composite.mean()),
                           "engaged":int((composite >= 4).sum()),
                           "not_engaged":int(((composite >= 3) & (composite < 4)).sum()),
                           "actively_disengaged":int((composite < 3).sum())})
    return pd.DataFrame(questions), pd.DataFrame(levels)

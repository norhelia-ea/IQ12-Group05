"""Descriptive, overlap and version-risk checks for inactive V3 experiments."""
import hashlib
from itertools import combinations
import math
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

from iq12.config import QUESTIONS
from data_generation.candidate_analysis import distribution


def protected_hashes(root):
    paths = []
    for folder in ["backend", "frontend/src", "scripts", "docs", "Goal Prompting", "RAG Model Documents", "knowledge/index", "data_generation"]:
        paths.extend(p for p in (root / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def history_hashes(path):
    if not Path(path).exists():
        return {}
    with sqlite3.connect(f"file:{Path(path).resolve()}?mode=ro", uri=True) as db:
        names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'") if r[0] != "sessions"]
        return {name:hashlib.sha256(repr(db.execute(f'SELECT * FROM "{name}" ORDER BY rowid').fetchall()).encode()).hexdigest() for name in names}


def correlation_summaries(rows):
    summaries = []
    def add(label, scope, team, year, data):
        d = distribution(data.r)
        d["percent_strict_040_to_085"] = float(100*((data.r > .4) & (data.r < .85)).mean())
        summaries.append({"dataset":label, "scope":scope, "team_id":team, "year":year,
                          **{k:v for k,v in d.items() if k != "bins"}, **d["bins"]})
    for label, frame in rows.groupby("dataset"):
        add(label, "all_55_team_year_contexts", "all", "2022-2026", frame[frame.scope == "team_year"])
        for (scope, team, year), data in frame.groupby(["scope", "team_id", "year"]):
            add(label, scope, team, year, data)
    return pd.DataFrame(summaries)


def engagement_realism(label, tables):
    frame = tables["synthetic_engagement"]
    values = frame[QUESTIONS].to_numpy()
    employee_scores = frame.iloc[:, :4].copy()
    employee_scores["engagement_score_q01_q12"] = frame[QUESTIONS[1:]].mean(axis=1)
    employee_scores["engagement_class"] = np.select(
        [employee_scores.engagement_score_q01_q12 >= 4, employee_scores.engagement_score_q01_q12 >= 3],
        ["Engaged", "Not engaged"], default="Actively disengaged")
    employee_scores.insert(0, "dataset", label)
    persistence = []
    for team in [*tables["teams"].team_id, "all"]:
        data = frame if team == "all" else frame[frame.team_id == team]
        for year in range(2022, 2026):
            before = data[data.survey_year == year].set_index("respondent_id").sort_index()
            after = data[data.survey_year == year+1].set_index("respondent_id").sort_index()
            assert before.index.equals(after.index)
            x, y = before[QUESTIONS].to_numpy(), after[QUESTIONS].to_numpy()
            persistence.append({"dataset":label, "team_id":team, "from_year":year, "to_year":year+1,
                                "employee_pairs":len(x), "same_item_response_percent":float(100*(x == y).mean()),
                                "identical_entire_survey_percent":float(100*(x == y).all(axis=1).mean()),
                                "mean_absolute_response_change":float(np.abs(x-y).mean()),
                                "large_response_change_percent":float(100*(np.abs(x-y) >= 3).mean()),
                                "composite_pearson_r":float(np.corrcoef(x[:,1:].mean(1), y[:,1:].mean(1))[0,1]),
                                **{f"{q}_persistence_r":float(np.corrcoef(x[:,i], y[:,i])[0,1]) for i,q in enumerate(QUESTIONS)}})
    quality = {"dataset":label, "response_cells":int(values.size),
               "floor_percent":float(100*(values == 1).mean()), "ceiling_percent":float(100*(values == 5).mean()),
               "response_category_counts":{str(k):int((values == k).sum()) for k in range(1,6)},
               "exactly_identical_five_year_surveys":sum(
                   g[QUESTIONS].drop_duplicates().shape[0] == 1 for _,g in frame.groupby("respondent_id"))}
    return employee_scores, pd.DataFrame(persistence), quality


def trio_overlap(findings):
    groups = {}
    for item in findings:
        if item["displayed"] and len(item["questions"]) == 3:
            key = tuple(item[k] for k in ("dataset", "threshold_exclusive", "team_id", "team", "year", "type"))
            groups.setdefault(key, []).append(set(item["questions"]))
    rows = []
    for key, triples in groups.items():
        edges = {tuple(sorted(pair)) for tri in triples for pair in combinations(tri,2)}
        nodes = sorted(set().union(*triples))
        cliques = []
        for size in range(4,len(nodes)+1):
            for candidate in combinations(nodes,size):
                if all(tuple(pair) in edges for pair in combinations(candidate,2)):
                    cliques.append(set(candidate))
        maximal = [c for c in cliques if not any(c < d for d in cliques)]
        rows.append(dict(zip(["dataset", "threshold_exclusive", "team_id", "team", "year", "type"], key)) |
                    {"trios":len(triples), "distinct_questions":len(nodes),
                     "trio_pairs_sharing_two_questions":sum(len(a & b) == 2 for a,b in combinations(triples,2)),
                     "trio_pairs_sharing_one_question":sum(len(a & b) == 1 for a,b in combinations(triples,2)),
                     "maximal_cliques":"; ".join(" / ".join(sorted(c)) for c in maximal),
                     "largest_complete_group":max([len(c) for c in maximal], default=3)})
    return pd.DataFrame(rows)


def concentration(counts):
    rows = []
    for (dataset,threshold), frame in counts.groupby(["dataset", "threshold_exclusive"]):
        teams = frame.groupby("team").three_node_detections.sum().sort_values(ascending=False)
        total = int(teams.sum())
        shares = teams / total if total else teams*0.
        rows.append({"dataset":dataset, "threshold_exclusive":threshold, "displayed_trios":total,
                     "teams_with_trios":int((teams > 0).sum()), "top_team":teams.index[0] if total else "None",
                     "top_team_trios":int(teams.iloc[0]), "top_team_percent":float(100*shares.iloc[0]),
                     "top_two_teams_percent":float(100*shares.iloc[:2].sum()),
                     "trio_share_hhi":float(np.square(shares).sum())})
    return pd.DataFrame(rows)


def identity_comparison(findings):
    default = {label:{i["id"]:i for i in findings if i["dataset"] == label and i["threshold_exclusive"] == .75}
               for label in ("Original", "V2", "V3")}
    rows = []
    for earlier in ("Original", "V2"):
        old, new = default[earlier], default["V3"]
        a, b = set(old), set(new)
        rows.append({"comparison":f"{earlier} to V3", "same_qualifying_ids":len(a & b),
                     "no_longer_qualifying_ids":len(a-b), "newly_qualifying_ids":len(b-a),
                     "shared_ids_with_display_state_changed":sum(old[k]["displayed"] != new[k]["displayed"] for k in a & b),
                     "shared_ids_with_progress_eligibility_changed":sum(old[k]["counts_toward_progress"] != new[k]["counts_toward_progress"] for k in a & b)})
    return pd.DataFrame(rows)

"""Goal Prompt §4: deterministic qualification, presentation and progress mapping."""
from itertools import combinations
import math
import numpy as np
from scipy.stats import norm, t
from .config import QUESTIONS

TIERS = [.05, .10, .15, .20]


def welch_from_summary(mean_t, var_t, n_t, mean_b, var_b, n_b):
    result = dict(team_mean=float(mean_t), benchmark_mean=float(mean_b), gap=float(mean_t - mean_b),
                  team_variance=float(var_t), benchmark_variance=float(var_b), team_n=int(n_t), benchmark_n=int(n_b))
    if n_t < 2 or n_b < 2:
        return {**result, "t_statistic": None, "df": None, "p_value": None, "warning": "Welch comparison not evaluable"}
    a, b = var_t / n_t, var_b / n_b
    denom = a + b
    if n_t < 2 or n_b < 2 or denom <= 0:
        return {**result, "t_statistic": None, "df": None, "p_value": None, "warning": "Welch comparison not evaluable"}
    statistic = (mean_t - mean_b) / math.sqrt(denom)
    df = denom ** 2 / (a ** 2 / (n_t - 1) + b ** 2 / (n_b - 1))
    return {**result, "t_statistic": float(statistic), "df": float(df), "p_value": float(2 * t.sf(abs(statistic), df))}


def fisher(rt, rb, nt, nb):
    result = {"team_r": float(rt) if np.isfinite(rt) else None,
              "benchmark_r": float(rb) if np.isfinite(rb) else None,
              "difference": float(rt-rb) if np.isfinite(rt-rb) else None,
              "team_n": int(nt), "benchmark_n": int(nb)}
    if nt <= 3 or nb <= 3 or not np.isfinite(rt + rb) or abs(rt) >= 1 or abs(rb) >= 1:
        return {**result, "z": None, "standard_error": None, "p_value": None, "warning": "Fisher comparison not evaluable"}
    se = math.sqrt(1 / (nt - 3) + 1 / (nb - 3))
    z = (np.arctanh(rt) - np.arctanh(rb)) / se
    return {**result, "z": float(z), "standard_error": se, "p_value": float(2 * norm.sf(abs(z)))}


def connected_qualifies(gaps, edges, positive):
    return all(g > 0 if positive else g < 0 for g in gaps) and all(np.isfinite(r) and r > .70 for r in edges)


def candidates(team, benchmark, team_id, year):
    x, y = team[QUESTIONS].to_numpy(dtype=float), benchmark[QUESTIONS].to_numpy(dtype=float)
    mt, mb, vt, vb = x.mean(0), y.mean(0), x.var(0, ddof=1), y.var(0, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        rt, rb = np.corrcoef(x, rowvar=False), np.corrcoef(y, rowvar=False)
    scores = {q: welch_from_summary(mt[i], vt[i], len(x), mb[i], vb[i], len(y)) for i, q in enumerate(QUESTIONS)}
    inventory = []
    def add(kind, indices, edges, p=None):
        qs = [QUESTIONS[i] for i in indices]
        identity = f"{team_id}:{year}:{kind}:{'-'.join(qs)}"
        inventory.append({"id": identity, "type": kind, "questions": qs, "edges": edges,
                          "scores": {q: scores[q] for q in qs}, "p_value": p,
                          "team_id": team_id, "year": int(year)})
    for i, q in enumerate(QUESTIONS):
        if scores[q]["p_value"] is not None:
            add("Score Difference", [i], [], scores[q]["p_value"])
    for indices in combinations(range(13), 2):
        a, b = indices
        evidence = fisher(rt[a,b], rb[a,b], len(x), len(y))
        edge = {"a": QUESTIONS[a], "b": QUESTIONS[b], **evidence}
        if evidence["p_value"] is not None:
            add("Unique Relationship", indices, [edge], evidence["p_value"])
    for size in [2, 3]:
        for indices in combinations(range(13), size):
            edges = [{"a": QUESTIONS[a], "b": QUESTIONS[b],
                      "team_r": float(rt[a,b]) if np.isfinite(rt[a,b]) else None,
                      "benchmark_r": float(rb[a,b]) if np.isfinite(rb[a,b]) else None,
                      "difference": float(rt[a,b]-rb[a,b]) if np.isfinite(rt[a,b]-rb[a,b]) else None}
                     for a, b in combinations(indices, 2)]
            for positive, kind in [(True, "Connected Strength"), (False, "Connected Weakness")]:
                if connected_qualifies([mt[i]-mb[i] for i in indices], [rt[a,b] for a,b in combinations(indices,2)], positive):
                    add(kind, indices, edges)
    return inventory, scores, rt


def qualifies(item, alpha):
    return item["type"].startswith("Connected") or item["p_value"] <= alpha


def coverage(items):
    return {q: sum(q in item["questions"] for item in items) for q in QUESTIONS}


def choose_tier(items):
    """Use the strictest tier satisfying the documented target; report shortfalls.

    Zero-coverage questions are permitted by §8. If the target cannot be reached,
    expose all four inventories and stop at the documented ceiling, without data tuning.
    """
    reports = []
    for alpha in TIERS:
        selected = [i for i in items if qualifies(i, alpha)]
        counts = coverage(selected)
        reports.append({"alpha": alpha, "counts": counts, "total": len(selected)})
    # §8 permits uneven counts. Never treat >4 as failure or remove qualified findings.
    # Do not relax solely for questions whose target is unattainable at every
    # allowed tier: §8 explicitly allows uneven coverage. Never tune the data.
    reachable = {q for q,v in reports[-1]["counts"].items() if v >= 2}
    for report in reports:
        if all(report["counts"][q] >= 2 for q in reachable):
            return report["alpha"], reports, any(v < 2 for v in report["counts"].values())
    return .20, reports, True


def map_issues(items):
    """Keep findings; map redundant lower-priority representations to one issue.

    Do not merge connected patterns merely for sharing a question. A Unique
    Relationship with a sign reversal retains its distinct issue.
    """
    connected = sorted([i for i in items if i["type"].startswith("Connected")], key=lambda x: (-len(x["questions"]), x["id"]))
    relationships = [i for i in items if i["type"] == "Unique Relationship"]
    for item in items:
        target = item
        if item["type"].startswith("Connected") and len(item["questions"]) == 2:
            parents = [c for c in connected if c["type"] == item["type"] and len(c["questions"]) == 3 and set(item["questions"]) <= set(c["questions"])]
            if parents:
                target = parents[0]
        elif not item["type"].startswith("Connected"):
            distinct_reversal = item["type"] == "Unique Relationship" and any(
                e["team_r"] * e["benchmark_r"] < 0 for e in item["edges"])
            containing = [c for c in connected if set(item["questions"]) <= set(c["questions"])]
            if containing and not distinct_reversal:
                target = containing[0]
            elif item["type"] == "Score Difference":
                containing = sorted([c for c in relationships if set(item["questions"]) <= set(c["questions"])], key=lambda x: x["id"])
                if containing:
                    target = containing[0]
        item["issue_id"] = target["id"]
        item["display_priority"] = 0 if item["type"].startswith("Connected") else 1 if item["type"] == "Unique Relationship" else 2
        item["primary_representation"] = target["id"] == item["id"]
    # Resolve score -> unique -> connected references without merging connected issues.
    mapping = {i["id"]: i["issue_id"] for i in items}
    for item in items:
        seen = set()
        while item["issue_id"] in mapping and mapping[item["issue_id"]] != item["issue_id"]:
            if item["issue_id"] in seen:
                break
            seen.add(item["issue_id"])
            item["issue_id"] = mapping[item["issue_id"]]
    return sorted(items, key=lambda x: (x["display_priority"], x["id"]))


def analyze(team, benchmark, team_id, year):
    items, scores, correlations = candidates(team, benchmark, team_id, year)
    alpha, ladder, shortfall = choose_tier(items)
    selected = [i for i in items if qualifies(i, alpha)]
    for item in selected:
        item["evidence_tier"] = alpha
        item["first_qualifying_tier"] = next(a for a in TIERS if qualifies(item,a))
        for score in item["scores"].values():
            score["evidence_tier"] = alpha
    return {"team_id": team_id, "year": year, "alpha": alpha, "coverage_shortfall": shortfall,
            "ladder": ladder, "coverage": coverage(selected), "inventory": map_issues(selected), "scores": scores,
            "correlations": [[float(r) if np.isfinite(r) else None for r in row] for row in correlations],
            "benchmark_definition": "Pooled individual responses from 20 independent healthcare organizations, same survey year; Willowmere excluded."}


def percentile(value, references):
    refs = np.asarray(references, dtype=float)
    return float(100 * ((refs < value).sum() + .5 * (refs == value).sum()) / len(refs))

"""Goal Prompt §4: deterministic qualification, presentation and progress mapping."""
from itertools import combinations
import math
import numpy as np
from scipy.stats import norm, t, false_discovery_control
from .config import QUESTIONS
from .contracts import detection_id, active_qualification_policy

QUALIFICATION_POLICY = active_qualification_policy()
ALPHA = QUALIFICATION_POLICY.alpha
# Internal evidence compatibility only: there is no adaptive ladder.
TIERS = [ALPHA]
DETECTION_TYPES = ("Score Difference", "Connected Strength", "Connected Weakness", "Unique Relationship")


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


def connected_qualifies(gaps, edges, positive, p_values):
    """Every item passes Welch and every positive edge exceeds the active gate."""
    size = len(gaps)
    if size not in {2, 3} or len(p_values) != size or len(edges) != size * (size - 1) // 2:
        return False
    return (
        all(g is not None and np.isfinite(g) and (g > 0 if positive else g < 0) for g in gaps)
        and all(p is not None and np.isfinite(p) and 0 <= p <= ALPHA for p in p_values)
        and all(r is not None and np.isfinite(r) and r > QUALIFICATION_POLICY.connected_r_min_exclusive for r in edges)
    )


def correlation_matrix(responses):
    """Shared Pearson calculation for qualification and descriptive history."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.corrcoef(responses, rowvar=False)


def candidates(team, benchmark, team_id, year):
    x, y = team[QUESTIONS].to_numpy(dtype=float), benchmark[QUESTIONS].to_numpy(dtype=float)
    mt, mb, vt, vb = x.mean(0), y.mean(0), x.var(0, ddof=1), y.var(0, ddof=1)
    rt, rb = correlation_matrix(x), correlation_matrix(y)
    scores = {q: welch_from_summary(mt[i], vt[i], len(x), mb[i], vb[i], len(y)) for i, q in enumerate(QUESTIONS)}
    inventory = []
    def add(kind, indices, edges, p=None):
        qs = [QUESTIONS[i] for i in indices]
        identity = detection_id(team_id, year, kind, qs)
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
                if connected_qualifies(
                    [mt[i]-mb[i] for i in indices],
                    [rt[a,b] for a,b in combinations(indices,2)], positive,
                    [scores[QUESTIONS[i]]["p_value"] for i in indices],
                ):
                    add(kind, indices, edges)
    return inventory, scores, rt


def qualifies(item):
    # Connected candidates already pass all direction, Welch and edge gates.
    if item["type"].startswith("Connected"):
        return True
    if item["type"] == "Unique Relationship" and len(item.get("questions", [])) == 3:
        edges = item["edges"]
        differences = [e.get("difference") for e in edges]
        return (len(edges) == 3
                and all(e.get("bh_adjusted_p_value") is not None
                        and np.isfinite(e["bh_adjusted_p_value"])
                        and 0 <= e["bh_adjusted_p_value"] <= ALPHA for e in edges)
                and all(d is not None and np.isfinite(d) for d in differences)
                and (all(d > 0 for d in differences) or all(d < 0 for d in differences)))
    p = item.get("bh_adjusted_p_value") if item["type"] == "Unique Relationship" and getattr(QUALIFICATION_POLICY,"unique_adjustment",None)=="BH" else item["p_value"]
    return p is not None and np.isfinite(p) and 0 <= p <= ALPHA


def prepare_fisher_evidence(items):
    """Reuse the validated preview BH adapter, before any qualification/display.

    Raw Fisher evidence is never overwritten. Fail closed on an incomplete family.
    """
    if getattr(QUALIFICATION_POLICY,"unique_adjustment",None)!="BH":
        return
    unique = [i for i in items if i["type"] == "Unique Relationship" and len(i["questions"]) == 2]
    if len(unique)!=78:
        raise ValueError("BH qualification requires all 78 evaluable Fisher comparisons")
    adjusted = false_discovery_control([i["p_value"] for i in unique],method="bh")
    for item,p in zip(unique,adjusted):
        item.update(raw_fisher_p_value=item["p_value"],bh_adjusted_p_value=float(p),bh_family_size=78,
                    qualification_method="within-team/year BH-FDR q <= 0.05")
        item["edges"][0].update(raw_fisher_p_value=item["p_value"],bh_adjusted_p_value=float(p),bh_family_size=78)


def add_unique_trios(items):
    """Group the already-adjusted 78 pair tests; never add tests to the BH family.

    This is a conjunction of three pairwise findings, not a joint Fisher test.
    Original-profile behavior and all existing pair identities remain unchanged.
    """
    if getattr(QUALIFICATION_POLICY, "unique_adjustment", None) != "BH":
        return
    pairs = {tuple(i["questions"]): i for i in items
             if i["type"] == "Unique Relationship" and len(i["questions"]) == 2 and qualifies(i)}
    existing = {i["id"] for i in items}
    for qs in combinations(QUESTIONS, 3):
        members = [pairs.get(pair) for pair in combinations(qs, 2)]
        if not all(members):
            continue
        first = members[0]
        trio = {"id": detection_id(first["team_id"], first["year"], "Unique Relationship", qs),
                "type": "Unique Relationship", "questions": list(qs),
                "team_id": first["team_id"], "year": first["year"],
                "edges": [dict(i["edges"][0]) for i in members],
                "scores": {q: next(i["scores"][q] for i in members if q in i["scores"]) for q in qs},
                "p_value": None, "bh_family_size": 78,
                "qualification_method": "All three pairwise BH-adjusted p <= 0.05; same benchmark-relative direction",
                "constituent_pair_ids": [i["id"] for i in members]}
        if qualifies(trio) and trio["id"] not in existing:
            trio["relationship_direction"] = "higher" if trio["edges"][0]["difference"] > 0 else "lower"
            items.append(trio)
            existing.add(trio["id"])


def coverage(items):
    return {q: sum(q in item["questions"] for item in items) for q in QUESTIONS}


def coverage_by_type(items):
    return {q: {kind: sum(q in i["questions"] and i["type"] == kind for i in items)
                for kind in DETECTION_TYPES} for q in QUESTIONS}


def choose_tier(items):
    """Compatibility name: fixed .05, descriptive coverage, no minimum target.

    The legacy shortfall field is null. Sparse/zero coverage never triggers
    relaxation, a different qualification rule or data generation.
    """
    selected = [i for i in items if qualifies(i)]
    return ALPHA, [{"alpha": ALPHA, "counts": coverage(selected), "total": len(selected)}], None


def map_issues(items):
    """Apply approved v2 presentation rules without deleting statistical findings.

    Links explain suppression/coverage only: they never transfer notes or status.
    The legacy issue_id alias is nullable and never points to another finding.
    """
    from .contracts import DetectionIdentity, DetectionPresentationContract
    connected = [i for i in items if i["type"].startswith("Connected")]
    representatives = {}
    for item in connected:
        parents = [c["id"] for c in connected if len(item["questions"]) == 2
                   and c["type"] == item["type"] and len(c["questions"]) == 3
                   and set(item["questions"]) <= set(c["questions"])]
        representatives[item["id"]] = tuple(sorted(parents))
    hidden = {}
    for item in items:
        if item["type"].startswith("Connected") and representatives[item["id"]]:
            hidden[item["id"]] = ("contained_connected_pair", representatives[item["id"]])
        elif item["type"] == "Unique Relationship":
            # Every edge of a qualifying trio is a qualifying Connected pair.
            # Include trios defensively so a suppressed pair cannot reappear.
            parents = {rep for c in connected if len(set(item["questions"]) & set(c["questions"])) >= 2
                       for rep in (representatives[c["id"]] or (c["id"],))}
            if parents:
                hidden[item["id"]] = ("connected_precedence", tuple(sorted(parents)))
    unique_trios = [i for i in items if i["type"] == "Unique Relationship"
                    and len(i["questions"]) == 3 and i["id"] not in hidden]
    for item in items:
        if item["type"] == "Unique Relationship" and len(item["questions"]) == 2 and item["id"] not in hidden:
            parents = tuple(sorted(t["id"] for t in unique_trios if set(item["questions"]) <= set(t["questions"])))
            if parents:
                hidden[item["id"]] = ("contained_unique_pair", parents)
    displayed_relationships = [i for i in items if i["type"] != "Score Difference" and i["id"] not in hidden]
    result = []
    for item in items:
        reason, reps = hidden.get(item["id"], (None, ()))
        covering = tuple(sorted(r["id"] for r in displayed_relationships
                                if set(item["questions"]) <= set(r["questions"]))) if item["type"] == "Score Difference" else ()
        contract = DetectionPresentationContract(identity=DetectionIdentity.parse(item["id"]),
            displayed=reason is None, suppression_reason=reason, represented_by_ids=reps,
            covered_by_displayed_relationship_ids=covering)
        metadata = contract.model_dump(exclude={"identity"})
        result.append({**item, **metadata, "issue_id": contract.progress_id,
                       "primary_representation": contract.displayed,
                       "display_priority": 0 if item["type"].startswith("Connected") else 1 if item["type"] == "Unique Relationship" else 2})
    return sorted(result, key=lambda x: (x["display_priority"], x["id"]))


def analyze(team, benchmark, team_id, year):
    items, scores, correlations = candidates(team, benchmark, team_id, year)
    prepare_fisher_evidence(items)
    add_unique_trios(items)
    alpha, ladder, shortfall = choose_tier(items)
    selected = [i for i in items if qualifies(i)]
    for item in selected:
        item["evidence_tier"] = alpha
        item["first_qualifying_tier"] = ALPHA
        for score in item["scores"].values():
            score["evidence_tier"] = alpha
    return {"team_id": team_id, "year": year, "alpha": alpha, "coverage_shortfall": shortfall,
            "ladder": ladder, "coverage": coverage(selected), "coverage_by_type": coverage_by_type(selected),
            "zero_detection_questions": [q for q, count in coverage(selected).items() if count == 0],
            "qualification_policy": QUALIFICATION_POLICY.model_dump(),
            "progress_mapping_status": "iq12-v2-independent-detections",
            "inventory": map_issues(selected), "scores": scores,
            "correlations": [[float(r) if np.isfinite(r) else None for r in row] for row in correlations],
            "benchmark_definition": "Pooled individual responses from 20 independent healthcare organizations, same survey year; Willowmere excluded."}


def percentile(value, references):
    refs = np.asarray(references, dtype=float)
    return float(100 * ((refs < value).sum() + .5 * (refs == value).sum()) / len(refs))

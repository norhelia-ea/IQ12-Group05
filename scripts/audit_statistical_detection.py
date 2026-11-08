"""Analysis-only audit: never changes the application, data or qualification policy.

Run: PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/audit_statistical_detection.py
Creates a new report/output directory and refuses to overwrite prior reports.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from collections import Counter
from itertools import combinations
import hashlib
import json
import math

import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control, norm

from iq12 import analytics
from iq12.config import QUESTIONS
from iq12.data import DataRepository
from data_generation.candidate_analysis import summarize_inventory
from data_generation.varied_correlations import load_tables
from data_generation.v3_analysis import protected_hashes, history_hashes


def adjustments(p):
    """Full-family BH and Holm adjusted p; no prefiltering by significance."""
    p = np.asarray(p, float)
    assert len(p) and np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()
    order = np.argsort(p, kind="stable")
    ranked = p[order]
    m = len(p)
    bh_sorted = np.minimum(1, np.minimum.accumulate((ranked*m/np.arange(1,m+1))[::-1])[::-1])
    holm_sorted = np.minimum(1, np.maximum.accumulate(ranked*np.arange(m,0,-1)))
    bh, holm = np.empty(m), np.empty(m)
    bh[order], holm[order] = bh_sorted, holm_sorted
    np.testing.assert_allclose(bh, false_discovery_control(p, method="bh"), atol=1e-14)
    assert np.all(bh >= p-1e-14) and np.all(holm >= p-1e-14)
    assert np.all((holm <= .05) <= (bh <= .05))
    return bh, holm


def table(frame, columns=None):
    f = frame if columns is None else frame[columns]
    def fmt(x):
        if isinstance(x, (float, np.floating)):
            return f"{x:.3e}" if 0 < abs(x) < .0001 else f"{x:.6f}"
        return str(x)
    return "\n".join(["| " + " | ".join(f.columns) + " |", "| " + " | ".join(["---"]*len(f.columns)) + " |"] +
                     ["| " + " | ".join(fmt(x) for x in row) + " |" for row in f.itertuples(index=False,name=None)])


def delta_bins(values):
    values = np.asarray(values)
    return dict(delta_lt_010=int((values < .1).sum()),
                delta_010_020=int(((values >= .1) & (values < .2)).sum()),
                delta_020_030=int(((values >= .2) & (values < .3)).sum()),
                delta_ge_030=int((values >= .3).sum()))


def validate_mapping(inv):
    """Independent checks of approved display/progress invariants, not count fixtures."""
    connected = [i for i in inv if i["type"].startswith("Connected")]
    visible_relationships = [i for i in inv if i["displayed"] and i["type"] != "Score Difference"]
    assert len({i["id"] for i in inv}) == len(inv)
    for i in inv:
        qs = set(i["questions"])
        if i["type"].startswith("Connected"):
            contained = len(qs)==2 and any(c["type"]==i["type"] and len(c["questions"])==3 and qs<=set(c["questions"]) for c in connected)
            assert i["displayed"] == (not contained)
        elif i["type"] == "Unique Relationship":
            assert i["displayed"] == (not any(qs<=set(c["questions"]) for c in connected))
        else:
            assert i["displayed"]
        covered = i["type"]=="Score Difference" and any(qs<=set(r["questions"]) for r in visible_relationships)
        assert i["counts_toward_progress"] == (i["displayed"] and not covered)
        assert i["progress_id"] == (i["id"] if i["counts_toward_progress"] else None)


def run():
    out = ROOT / "analysis/statistical_detection_audit"
    report = ROOT / "docs/STATISTICAL_DETECTION_AUDIT.md"
    if out.exists() or report.exists():
        raise FileExistsError("Audit outputs already exist; review them rather than overwrite")
    protected = protected_hashes(ROOT)
    # This task's new analysis source is recorded separately from protected app files.
    protected.pop(str(Path(__file__).resolve().relative_to(ROOT)), None)
    history = history_hashes(ROOT / "runtime/iq12.sqlite3")
    repo = DataRepository()
    datasets = {"Original":repo.tables["willowmere"],
                "V2":load_tables(ROOT / "data_generation/willowmere/candidates/varied_correlations_v2/outputs"),
                "V3":load_tables(ROOT / "data_generation/willowmere/candidates/varied_correlations_v3/outputs")}
    pairs, contexts, inventories = [], [], {}
    for label, tables in datasets.items():
        for team in tables["teams"].to_dict("records"):
            for year in range(2022,2027):
                frame = tables["synthetic_engagement"]
                frame = frame[(frame.team_id == team["team_id"]) & (frame.survey_year == year)]
                benchmark = repo.benchmark_year(year)
                result = analytics.analyze(frame,benchmark,team["team_id"],year)
                inv = result["inventory"]
                validate_mapping(inv)
                inventories[label,team["team_id"],year] = inv
                ctx = dict(dataset=label,team_id=team["team_id"],team=team["team_name"],year=year)
                contexts.append({**ctx, **summarize_inventory(inv), "team_n":len(frame), "benchmark_n":len(benchmark)})
                rt = analytics.correlation_matrix(frame[QUESTIONS].to_numpy(float))
                rb = analytics.correlation_matrix(benchmark[QUESTIONS].to_numpy(float))
                for a,b in combinations(range(13),2):
                    qa,qb = QUESTIONS[a],QUESTIONS[b]
                    edge = analytics.fisher(rt[a,b],rb[a,b],len(frame),len(benchmark))
                    assert edge["p_value"] is not None
                    # Independently reconstruct the two-sided Fisher test.
                    se = math.sqrt(1/(len(frame)-3)+1/(len(benchmark)-3))
                    z = (math.atanh(rt[a,b])-math.atanh(rb[a,b]))/se
                    assert math.isclose(edge["z"],z,rel_tol=1e-12,abs_tol=1e-12)
                    assert math.isclose(edge["p_value"],2*norm.sf(abs(z)),rel_tol=1e-11,abs_tol=1e-14)
                    uid = next((i for i in inv if i["type"] == "Unique Relationship" and i["questions"] == [qa,qb]),None)
                    displayed_other = [i for i in inv if i["displayed"] and (qa in i["questions"] or qb in i["questions"]) and i is not uid]
                    pairs.append({**ctx,"a":qa,"b":qb,"pair":qa+"–"+qb, **edge,
                                  "abs_delta_r":abs(edge["difference"]),
                                  "r_gt_070":bool(rt[a,b] > .7),"r_gt_075":bool(rt[a,b] > .75),
                                  "a_welch_p":result["scores"][qa]["p_value"],
                                  "b_welch_p":result["scores"][qb]["p_value"],
                                  "a_gap":result["scores"][qa]["gap"],"b_gap":result["scores"][qb]["gap"],
                                  "either_score_significant":any(result["scores"][q]["p_value"] <= .05 for q in [qa,qb]),
                                  "both_scores_significant":all(result["scores"][q]["p_value"] <= .05 for q in [qa,qb]),
                                  "unique_qualified":uid is not None,"unique_displayed":bool(uid and uid["displayed"]),
                                  "other_displayed_findings_sharing_question":len(displayed_other)})
    pairs, contexts = pd.DataFrame(pairs),pd.DataFrame(contexts)
    assert len(pairs) == 3*55*78 and len(contexts) == 165
    families = {"local78":["dataset","team_id","year"],"year858":["dataset","year"],"all4290":["dataset"]}
    family_rows = []
    for name, group in families.items():
        for keys, frame in pairs.groupby(group):
            bh,holm = adjustments(frame.p_value)
            pairs.loc[frame.index,name+"_bh_p"] = bh
            pairs.loc[frame.index,name+"_holm_p"] = holm
            family_rows.append({**dict(zip(group,keys if isinstance(keys,tuple) else (keys,))),
                                "family":name,"tests":len(frame),"raw":int((frame.p_value <= .05).sum()),
                                "bh":int((bh <= .05).sum()),"holm":int((holm <= .05).sum())})
    summaries = []
    for (label,tid,year),frame in pairs.groupby(["dataset","team_id","year"]):
        inv = inventories[label,tid,year]
        base = contexts[(contexts.dataset==label)&(contexts.team_id==tid)&(contexts.year==year)].iloc[0].to_dict()
        visible = frame[frame.unique_displayed]
        row = {**base,**delta_bins(visible.abs_delta_r),
               "displayed_delta_min":visible.abs_delta_r.min(),"displayed_delta_median":visible.abs_delta_r.median(),
               "displayed_delta_max":visible.abs_delta_r.max(),"all78_delta_median":frame.abs_delta_r.median(),
               "displayed_unique_share_relationships":len(visible)/max(1,base["two_node_detections"]+base["three_node_detections"])}
        for scope in families:
            for method in ["bh","holm"]:
                accepted = frame[frame[f"{scope}_{method}_p"] <= .05]
                allowed = {tuple(sorted([i.a,i.b])) for i in accepted.itertuples()}
                # Diagnostic remapping only, no mutation of production results.
                filtered = [i for i in inv if i["type"] != "Unique Relationship" or tuple(i["questions"]) in allowed]
                mapped = analytics.map_issues(filtered)
                s = summarize_inventory(mapped)
                row[f"{scope}_{method}_raw_unique"] = len(accepted)
                row[f"{scope}_{method}_displayed_unique"] = s["displayed_unique_relationship"]
                row[f"{scope}_{method}_progress"] = s["distinct_progress_items"]
        summaries.append(row)
    summaries = pd.DataFrame(summaries)
    nursing = pairs[(pairs.dataset=="Original")&(pairs.team=="Nursing")&(pairs.year==2026)].copy()
    displayed = nursing[nursing.unique_displayed].copy()
    assert len(nursing)==78 and len(displayed)==41
    displayed["delta_rank"] = displayed.abs_delta_r.rank(ascending=False,method="min").astype(int)
    displayed["p_rank"] = displayed.p_value.rank(ascending=True,method="min").astype(int)
    displayed = displayed.sort_values(["abs_delta_r","pair"],ascending=[False,True])
    nsum = summaries[(summaries.team=="Nursing")&(summaries.year==2026)].copy()
    ns = nsum[nsum.dataset=="Original"].iloc[0]
    occurrences = Counter(q for row in displayed.itertuples() for q in [row.a,row.b])
    n_inv = inventories["Original",ns.team_id,2026]
    qrows = []
    for q in QUESTIONS:
        edges = displayed[(displayed.a==q)|(displayed.b==q)]
        qrows.append(dict(question=q,displayed_unique_occurrences=occurrences[q],
                          partners=", ".join(sorted({r.b if r.a==q else r.a for r in edges.itertuples()})),
                          welch_p=float(nursing.loc[nursing.a==q,"a_welch_p"].iloc[0]) if any(nursing.a==q) else float(nursing.loc[nursing.b==q,"b_welch_p"].iloc[0])))
    qrows = pd.DataFrame(qrows)
    graph_edges = {frozenset([r.a,r.b]) for r in displayed.itertuples()}
    triangles = [trio for trio in combinations(QUESTIONS,3) if all(frozenset(e) in graph_edges for e in combinations(trio,2))]
    edge_pairs = list(combinations(list(graph_edges),2))
    shared_pairs = sum(bool(a&b) for a,b in edge_pairs)
    remaining = set(q for e in graph_edges for q in e)
    components = []
    while remaining:
        seen,stack = set(),[next(iter(remaining))]
        while stack:
            q=stack.pop()
            if q in seen: continue
            seen.add(q)
            stack.extend(set().union(*(e for e in graph_edges if q in e))-seen)
        components.append(sorted(seen));remaining-=seen
    # Reconcile prior published analysis without relying on it for calculation.
    prior = pd.read_csv(ROOT/"data_generation/willowmere/candidates/varied_correlations_v3/analysis/team_year_counts.csv")
    prior = prior[prior.threshold_exclusive==.75]
    checks = [c for c in contexts if c in prior and c not in {"dataset","team_id","team","year"}]
    merged = contexts.merge(prior,on=["dataset","team_id","year"],suffixes=("_audit","_prior"))
    assert len(merged)==165
    for c in checks: assert np.array_equal(merged[c+"_audit"],merged[c+"_prior"]),c
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in protected.items())
    assert history_hashes(ROOT/"runtime/iq12.sqlite3")==history
    out.mkdir(parents=True)
    outputs = {"all_pair_tests.csv":pairs,"all_contexts.csv":summaries,"correction_families.csv":pd.DataFrame(family_rows),
               "nursing_2026_all78.csv":nursing,"nursing_2026_by_delta.csv":displayed,
               "nursing_2026_by_significance.csv":displayed.sort_values(["p_value","pair"]),"nursing_2026_question_overlap.csv":qrows}
    for name,frame in outputs.items(): frame.to_csv(out/name,index=False,float_format="%.17g")
    write_report(report,pairs,summaries,displayed,nsum,qrows,triangles,shared_pairs,components)
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in protected.items())
    assert history_hashes(ROOT/"runtime/iq12.sqlite3")==history
    proof={"unchanged_preexisting_files":len(protected),"unchanged_history_tables":len(history),
           "fisher_pairs_recomputed":len(pairs),"contexts_recomputed":len(contexts),
           "prior_context_counts_reconciled":len(merged),"bh_independently_checked_against_scipy":True,
           "protected_sha256":protected,"history_sha256":history,
           "analysis_script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "output_sha256":{name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in outputs}}
    (out/"verification.json").write_text(json.dumps(proof,indent=2)+"\n")
    print(nsum[["dataset","team_n","benchmark_n","raw_unique_relationship","displayed_unique_relationship","local78_bh_raw_unique","local78_holm_raw_unique","distinct_progress_items"]].to_string(index=False))
    print(f"Report: {report.relative_to(ROOT)}; {len(pairs)} Fisher tests independently reconstructed; {len(protected)} files and {len(history)} history tables unchanged")


def write_report(path,pairs,summaries,displayed,nsum,qrows,triangles,shared_pairs,components):
    ns = nsum[nsum.dataset=="Original"].iloc[0]
    orig = summaries[summaries.dataset=="Original"]
    dataset_rows=[]
    for label,frame in summaries.groupby("dataset",sort=False):
        p = pairs[pairs.dataset==label]
        vis = p[p.unique_displayed]
        dataset_rows.append(dict(dataset=label,raw_unique=int(frame.raw_unique_relationship.sum()),
                                 displayed_unique=int(frame.displayed_unique_relationship.sum()),
                                 local_BH=int(frame.local78_bh_raw_unique.sum()),local_Holm=int(frame.local78_holm_raw_unique.sum()),
                                 global_BH=int(frame.all4290_bh_raw_unique.sum()),global_Holm=int(frame.all4290_holm_raw_unique.sum()),
                                 median_displayed_delta=float(vis.abs_delta_r.median()),
                                 contexts_UR_ge_30=int((frame.displayed_unique_relationship>=30).sum()),
                                 contexts_UR_ge_40=int((frame.displayed_unique_relationship>=40).sum()),
                                 min_displayed_UR=int(frame.displayed_unique_relationship.min()),
                                 median_displayed_UR=float(frame.displayed_unique_relationship.median()),
                                 max_displayed_UR=int(frame.displayed_unique_relationship.max())))
    totals=pd.DataFrame(dataset_rows)
    correction_rows=[]
    for label in ["Original","V2","V3"]:
        sub=nsum[nsum.dataset==label].iloc[0]
        for scope,m in [("local78",78),("year858",858),("all4290",4290)]:
            correction_rows.append(dict(dataset=label,family=scope,family_size=m,
                                        Nursing_raw=int(sub.raw_unique_relationship),
                                        BH_qualified=int(sub[f"{scope}_bh_raw_unique"]),
                                        BH_displayed=int(sub[f"{scope}_bh_displayed_unique"]),
                                        Holm_qualified=int(sub[f"{scope}_holm_raw_unique"]),
                                        Holm_displayed=int(sub[f"{scope}_holm_displayed_unique"])))
    bins=pd.DataFrame([{"scope":"Original Nursing displayed",**delta_bins(displayed.abs_delta_r)},
                       {"scope":"Original Nursing all 78",**delta_bins(pairs[(pairs.dataset=="Original")&(pairs.team=="Nursing")&(pairs.year==2026)].abs_delta_r)}])
    for label in ["V2","V3"]:
        f=pairs[(pairs.dataset==label)&(pairs.team=="Nursing")&(pairs.year==2026)&pairs.unique_displayed]
        bins=pd.concat([bins,pd.DataFrame([{"scope":label+" Nursing displayed",**delta_bins(f.abs_delta_r)}])],ignore_index=True)
    rank=displayed.copy()
    rank["n_team/benchmark"] = rank.team_n.astype(str)+"/"+rank.benchmark_n.astype(str)
    rank["significant_score"] = rank.apply(lambda r:", ".join(q for q,p in [(r.a,r.a_welch_p),(r.b,r.b_welch_p)] if p<=.05) or "none",axis=1)
    rank["overlap_other_findings"] = rank.other_displayed_findings_sharing_question
    sparse=orig.sort_values("displayed_unique_relationship",ascending=False).head(10)
    all55=summaries.pivot(index=["team","year"],columns="dataset",values=["displayed_unique_relationship","local78_bh_raw_unique"])
    all55.columns=[("UR_displayed_" if metric=="displayed_unique_relationship" else "BH_qualified_")+label for metric,label in all55.columns]
    all55=all55.reset_index()
    mean_n=summaries[summaries.dataset=="Original"][["team","team_n"]].drop_duplicates().sort_values("team_n")
    benchmark_sizes=pairs[(pairs.dataset=="Original")&(pairs.team=="Nursing")][["year","benchmark_n"]].drop_duplicates()
    all_nursing=pairs[(pairs.dataset=="Original")&(pairs.team=="Nursing")&(pairs.year==2026)]
    high_edges=all_nursing[all_nursing.r_gt_075].copy()
    high_edges["why_not_connected"] = high_edges.apply(lambda r:
        "Opposite score directions" if r.a_gap*r.b_gap<0 else
        "Q10 fails Welch p<=.05" if (r.a_welch_p>.05 or r.b_welch_p>.05) else "Investigate",axis=1)
    whole_counts=summaries.groupby("dataset",sort=False)[[
        "displayed_score_difference","displayed_unique_relationship","displayed_connected_strength",
        "displayed_connected_weakness","two_node_detections","three_node_detections",
        "retained_total","distinct_progress_items"]].sum().reset_index()
    global_delta=[]
    for label,g in pairs.groupby("dataset",sort=False):
        for scope,f in [("all 4290 pairs",g),("displayed Unique",g[g.unique_displayed])]:
            global_delta.append(dict(dataset=label,scope=scope,n=len(f),minimum=f.abs_delta_r.min(),
                                     q25=f.abs_delta_r.quantile(.25),median=f.abs_delta_r.median(),
                                     q75=f.abs_delta_r.quantile(.75),maximum=f.abs_delta_r.max(),
                                     **delta_bins(f.abs_delta_r)))
    strongest=displayed.iloc[0]
    weakest=displayed.sort_values("abs_delta_r").iloc[0]
    negative=int((displayed.difference<0).sum())
    nr=[i for i in orig.itertuples() if i.team=="Nursing" and i.year==2026][0]
    # Source locations resolved against current files, rather than historical reports.
    def ref(file,needle):
        lines=(ROOT/file).read_text().splitlines()
        line=next(i for i,s in enumerate(lines,1) if needle in s)
        return f"`{file}:{line}`"
    refs={"fisher":ref("backend/iq12/analytics.py","def fisher("),
          "candidates":ref("backend/iq12/analytics.py","def candidates("),
          "qualifies":ref("backend/iq12/analytics.py","def qualifies("),
          "map":ref("backend/iq12/analytics.py","def map_issues("),
          "connected":ref("backend/iq12/analytics.py","def connected_qualifies("),
          "analyze":ref("backend/iq12/analytics.py","def analyze("),
          "repo":ref("backend/iq12/data.py","class DataRepository"),
          "benchmark":ref("backend/iq12/data.py","def benchmark_year("),
          "progress":ref("backend/iq12/main.py","def progress_payload("),
          "contract":ref("backend/iq12/contracts.py","def counts_toward_progress("),
          "generator":ref("data_generation/generator.py","employee_factors ="),
          "loadings":ref("data_generation/generator.py","loadings ="),
          "v2":ref("data_generation/varied_correlations.py","def generate_candidate("),
          "v3":ref("data_generation/ordinal_v3.py","def generate("),
          "policy":ref("backend/iq12/contracts.py","class V2QualificationPolicy")}
    blocks=["# Statistical Detection Audit — Original, V2 and V3\n\nAnalysis only. Current local source/data recomputed; no live GWU requests, generation, activation, application changes or migrations.\n",
    "## 1. Executive summary\n",
    f"**Confirmed: Original Nursing 2026 has {len(displayed)} displayed Unique Relationships, no Connected Strength/Weakness, and {int(ns.distinct_progress_items)} distinct progress items.** The 41 are different question pairs, not independently validated managerial problems. All pass the current unadjusted Fisher rule; no display bug or accidental duplicate ID explains this count.\n",
    f"Within the full 78-pair Nursing family, **BH q=.05 retains {int(ns.local78_bh_raw_unique)} and Holm alpha=.05 retains {int(ns.local78_holm_raw_unique)}**. These diagnostics do not change the official detector. The source explicitly forbids an additional pairwise correction (Goal Prompt v2 §4.6), so adoption would require an approved methodological change. A loss after correction does not prove a finding false, and survival does not establish practical importance.\n",
    f"The displayed |delta r| range is {displayed.abs_delta_r.min():.6f}–{displayed.abs_delta_r.max():.6f}, median {displayed.abs_delta_r.median():.6f}. {int((displayed.abs_delta_r<.1).sum())}/41 are below .10; {int((displayed.abs_delta_r<.2).sum())}/41 below .20. {negative}/41 are weaker than the benchmark. The combination of many available pairs, model/population heterogeneity, pooled benchmark comparisons and no multiplicity correction contributes to volume. Multiplicity alone cannot be assigned a causal share from these data.\n",
    "**Conclusion:** do not generate V4 or alter thresholds merely to reduce counts. The immediate review should distinguish the complete qualified evidence inventory from managerial review priority and completion semantics. No silent suppression or arbitrary maximum is warranted by this audit.\n",
    "## 2. Authoritative requirements and implementation evidence\n",
    "Primary source: `Goal Prompting/IQ12_Codex_Goal_Promp v2.docx`. §4.2 fixes alpha=.05 and frames tests as exploratory evidence. §4.6 qualifies Unique by two-sided Fisher p≤.05, says **‘Do not apply an additional correction across the tested question pairs’**, permits stronger/weaker/reversed associations and forbids inventing a practical-difference gate. §§4.4–4.5 and §4.7 require same-direction significant score differences and every Connected edge strictly >.75, sizes two/three only. §4.8 separates qualification, presentation and progress. Later confirmed conversation decisions specify same-type contained-pair suppression, independent displayed trios/relationships and covered-Score progress exclusion.\n",
    table(pd.DataFrame([{"item":k,"current_source":v} for k,v in refs.items()])),
    "\nThe older complementary methodology is subordinate to v2 where it differs. No discrepancy identified here authorizes a change to the approved policy. The previously generated V3 report was used only as a reconciliation check; all counts/tests below were recalculated from current CSVs and source.\n",
    "## 3. Complete Original Nursing 2026 relationship audit\n",
    f"Nursing sample N={int(ns.team_n)}; same-year pooled benchmark N={int(ns.benchmark_n)}, from 20 independent benchmark organizations/220 teams, Willowmere excluded. Separate respondent, team and organization IDs are checked in {refs['repo']}. Positive delta means stronger in Nursing. All 41 rows qualify and display at the official .75 Connected gate; that gate is **not** a Unique qualification requirement.\n",
    "### 3.1 Ranked by absolute correlation difference (descending)\n",
    "Fisher z is signed; raw p is two-sided. `significant_score` names the question(s) passing Welch p≤.05 regardless of direction; gaps and both p-values are in the companion CSV. Overlap counts other displayed findings sharing at least one question, including Score Differences; this is descriptive, not a suppression criterion.\n",
    table(rank,["delta_rank","pair","team_r","benchmark_r","abs_delta_r","z","p_value","n_team/benchmark","r_gt_070","r_gt_075","significant_score","overlap_other_findings"]),
    "\n### 3.2 Separate ranking by statistical significance (ascending raw p)\n",
    table(rank.sort_values(["p_value","pair"]),["p_rank","pair","p_value","local78_bh_p","local78_holm_p","abs_delta_r","delta_rank"]),
    f"\nLargest observed difference: {strongest.pair}, Nursing r={strongest.team_r:.6f}, benchmark r={strongest.benchmark_r:.6f}, |delta|={strongest.abs_delta_r:.6f}, p={strongest.p_value:.6g}. Smallest displayed difference: {weakest.pair}, |delta|={weakest.abs_delta_r:.6f}, p={weakest.p_value:.6g}. Statistical rank and effect-size rank need not agree because Fisher transformation is nonlinear.\n",
    f"{int(displayed.r_gt_070.sum())}/41 team correlations exceed .70; {int(displayed.r_gt_075.sum())}/41 exceed .75. {int(displayed.either_score_significant.sum())} pairs have at least one significant Welch result, {int(displayed.both_scores_significant.sum())} have both. Still no pair passes **all** same-direction Welch and r>.75 gates. High r and correlation-difference significance answer different questions.\n",
    "### 3.3 Exact explanation for absence of Connected findings\n\nOf all 78 Nursing pairs, only these three exceed .75. Every other pair fails the strict correlation gate. Each of these three fails another mandatory criterion:\n",
    table(high_edges,["pair","team_r","a_gap","b_gap","a_welch_p","b_welch_p","why_not_connected"]),
    "\nQ00–Q08 has significant scores in opposite directions. Q00–Q10 also has opposite directions and Q10 is nonsignificant. Q04–Q10 has both scores below benchmark but Q10 is nonsignificant. No Connected pair qualifies, so no trio can satisfy every pair/item gate either. This is a verified application of the required rules, not a missing display.\n",
    "## 4. Multiple-comparison diagnostics\n",
    "### Test accounting and correction families\n\nEach team/year evaluates C(13,2)=**78 Fisher comparisons**, including Q00, and **13 two-sided Welch comparisons**. Across 55 contexts: **4,290 Fisher + 715 Welch = 5,005 scalar hypothesis tests** per dataset. This excludes descriptive correlations and reuses each question's Welch evidence within Connected candidates. The engine checks 78 pair + 286 trio subsets against Strength and Weakness predicates; these are composite gates, not 728 new Fisher tests. Repeated calculation of the same scalar result does not create a different hypothesis.\n\nThe correction diagnostics use **every one of the 78 Fisher p-values**, never only the 41 selected/displayed results. Welch and Connected qualification stay untouched. The family sizes are:\n\n- **local78:** one dataset/team/year, the immediate selected analysis; primary diagnostic.\n- **year858:** one dataset/year across 11 teams (11×78); relevant to exploring all teams in that survey wave.\n- **all4290:** one dataset across all teams/years (55×78); relevant to searching the entire demo.\n\nThe broader families are alternative review scopes, not a uniquely mandated choice. Original/V2/V3 are separate families, because they are alternative response scenarios rather than three independent studies. Do not choose a family based on which result is preferred.\n",
    table(pd.DataFrame(correction_rows)),
    "\nBH adjusted p is min over higher ranks of m×p/rank, capped at 1. Holm adjusted p is the running maximum of (m−rank+1)×p, capped at 1. Both are restored to original pair order. Independent BH calculations agree with SciPy `false_discovery_control(method='bh')` for every family. Official scalar p-values are independently reconstructed from atanh(r), SE and the normal tail.\n\nBH controls expected false discovery proportion under independence or appropriate positive dependence; the required dependence property is **not established here**. Shared questions, shared benchmark and repeated waves make tests dependent, so these are sensitivity diagnostics, not a certified FDR procedure for this design. Holm controls familywise error under arbitrary dependence **if the input p-values are valid**; it does not repair clustering/model misspecification. Corrections cannot reveal which individual observations are ‘false positives.’\n\nUnder the illustrative global null with valid size-.05 tests, the expected raw false rejections would be 78×.05=3.9 per context, or 214.5 across 4,290 tests. This expectation does not require independent tests, but the probability of at least one rejection does. It is not an estimate of false findings in this non-null synthetic dataset. Do not call all 41 false positives or attribute their number solely to multiplicity.\n",
    "### Benchmark reuse, dependence and sample sizes\n",
    table(benchmark_sizes),
    "\nWithin each year the exact same pooled benchmark respondents are reused for all teams and all pairs. A participant contributes to multiple item pairs; pairs sharing a question are dependent. Stable anonymous employees are observed again across years in both Willowmere and benchmark. The implementation analyzes each year separately, so it does **not** count five repeated rows as five independent employees within a single year's Fisher test; however, the 55 contexts and global family are not independent.\n",
    table(mean_n),
    f"\nFisher SE = sqrt(1/(N_team−3)+1/(N_benchmark−3)). For Nursing 2026 it is {all_nursing.standard_error.iloc[0]:.6f}; the team term is {100*(1/(ns.team_n-3))/(1/(ns.team_n-3)+1/(ns.benchmark_n-3)):.3f}% of its variance. The large benchmark does not eliminate team uncertainty, and smaller teams generally need a larger transformed difference. No subject-cluster, team-cluster, organization-cluster or repeated-measures adjustment occurs in {refs['fisher']}; pooling treats rows as the independent sampling units.\n",
    "## 5. Practical-significance diagnostics\n",
    table(bins),
    "\nThe bins are descriptive only. No accepted managerial minimum important correlation difference is defined by the Goal Prompt, and .10/.20/.30 are not new rules. At a high baseline correlation even a fairly small raw difference can have a sizable atanh difference; sample size and baseline r both affect p. Conversely a large noisy difference may not qualify. No causal or managerial benefit follows from a p-value alone. Pair-specific scatterplots/context, uncertainty, manager judgment and research support would be needed to assess actionability.\n",
    "## 6. Redundancy, overlap and actual progress meaning\n",
    table(qrows),
    f"\nThe 41 edges have **82 question appearances** across {sum(qrows.displayed_unique_occurrences>0)} questions. Among C(41,2)=820 edge-pairs, **{shared_pairs} share one question**. The graph has {len(components)} connected component(s): {components}. It contains **{len(triangles)} complete three-question cycles** of Unique edges. These are network-overlap diagnostics, **not** qualified Connected trios and must not be displayed as such.\n",
    "Several pairs can reflect one broad shift in a shared response factor; overlap does not establish that they are one actionable cause. Conversely two relationships sharing a question may represent different meaningful dynamics. Neither the pair test nor the graph can identify a definitive number of managerial issues.\n",
    f"`map_issues` ({refs['map']}) works as documented: same-type Connected pairs contained in a qualifying trio are hidden; Unique covering the same Connected edge is hidden even if its Connected pair is itself suppressed; overlapping displayed trios remain separate. Score Differences remain visible but do not add progress where a displayed relationship covers that question. Nursing has no Connected findings, so none of its qualifying Unique pairs is suppressed for Connected precedence. No rule merges two Unique pairs solely because they share a question, and this is intentional under confirmed independent-completion decisions.\n",
    f"Progress uses {refs['contract']} and {refs['progress']}: each eligible displayed relationship ID, plus any uncovered qualifying Score Difference, contributes one item. Nursing 2026 has **{int(ns.displayed_score_difference)} displayed Score Differences + 41 Unique pairs = {int(ns.retained_total)} retained findings**, but **{int(ns.distinct_progress_items)} progress items**. This is an inventory of distinct tracked statistical findings, **not** a verified count of distinct underlying organizational problems. It is the denominator, not the manager's actual completed count; this audit does not inspect or alter completion values. A relationship can appear under both questions but has one ID; per-question denominators overlap and must not be summed for team total. Saving notes never completes another relationship.\n",
    "## 7. Original / V2 / V3 comparison\n\n### Nursing 2026, current .75 Connected gate\n",
    table(nsum,["dataset","raw_unique_relationship","displayed_unique_relationship","displayed_score_difference","displayed_connected_strength","displayed_connected_weakness","two_node_detections","three_node_detections","retained_total","distinct_progress_items","displayed_delta_min","displayed_delta_median","displayed_delta_max"]),
    "\nConnected counts combine pairs and trios. Type counts and relationship-size counts overlap; do not add both sets. Nursing classification in each candidate is recalculated from that candidate's own responses against the unchanged benchmark. Adjusted raw/displayed counts for Nursing are in §4 and effect-size bins in §5.\n\n### Across all 55 contexts per dataset\n",
    table(totals),
    "\n### Overall displayed findings and progress, official threshold\n",
    table(whole_counts),
    "\n### Correlation-difference distributions across all contexts\n",
    table(pd.DataFrame(global_delta)),
    "\nThe ≥30/≥40 columns are descriptive volume flags, not recommended caps or detection criteria. `local_BH` is the sum of separate 78-test families; it does not promise joint FDR control across all 55. `global_BH` uses one 4,290-test family. All adjusted counts in this table are statistical qualifications before display precedence.\n\n### Full 55-context comparison\n",
    table(all55),
    "\n### Largest Original Unique inventories\n",
    table(sparse,["team","year","team_n","raw_unique_relationship","displayed_unique_relationship","local78_bh_raw_unique","local78_holm_raw_unique","displayed_connected_strength","displayed_connected_weakness","distinct_progress_items"]),
    "\n### Data-generation versus detector-design mechanisms\n",
    f"**Verified generator facts:** Original {refs['generator']} and {refs['loadings']} sample strong common employee factors and question loadings separately for each team/organization, then discretize noisy latent responses. The benchmark pools 20 organizations and 220 teams with different offsets/loadings; Willowmere tests one team against that heterogeneous pooled reference. Thus within-team covariance and pooled covariance describe different mixtures. This can create legitimate correlation differences under the specified estimand even with no intentionally planted Unique targets. Pooled covariance combines within-group covariance and between-group mean covariance; it is not the average team correlation.\n",
    f"V2 ({refs['v2']}) preserves each question's team/year frequencies but changes joint associations via a copula/rank reassignment; V3 ({refs['v3']}) newly simulates responses with shared measurement structure and team/year variation, changing both joint and marginal distributions. Their benchmark is identical. The volume comparisons show that varying covariance alone and fresh synthesis do not automatically resolve Unique prevalence. **Reasonable inference:** broad latent shifts can generate clusters of pairwise contrasts, while a pairwise detector enumerates each contrast separately. This is not proof that any exact cluster is one issue or that the generator was tuned for findings.\n\n**Detector/product design:** 78 eligible pair comparisons, unadjusted Fisher qualification without an effect-size gate, a much stricter independent Connected gate, and one progress ID per displayed relationship naturally permit many Unique-only findings. Unique means ‘different from benchmark,’ not ‘high correlation’ or ‘weakness.’ Lowering Connected r can relabel/suppress some Unique edges but does not reduce raw Fisher qualifications or solve the multiplicity/model-estimand questions.\n",
    "## 8. Statistical assumptions and limitations\n",
    "| Topic | Verified implementation / limitation | Interpretation |\n| --- | --- | --- |\n| Fisher approximation | atanh(r) difference with SE sqrt(1/(n1−3)+1/(n2−3)); normal two-sided tail; no ordinal/distribution correction | Classical approximation assumes independent observations and approximately appropriate bivariate sampling distributions. Five-category bounded items, mixtures and modest team N can affect calibration. |\n| Independent samples | Willowmere and benchmark IDs do not overlap; separately seeded generation | No direct sample overlap. Disjoint IDs alone cannot establish empirical independence; shared model assumptions/population structure still matter. |\n| Benchmark estimand | Same-year pooled individual responses across organizations/teams | Compares team correlation to the pooled population correlation, not to the distribution of comparable team correlations or a role-matched reference. This matches the current specified scope; a different estimand needs approval. |\n| Clustering | n is number of rows, not effective cluster sample size | No cluster-robust or hierarchical uncertainty. Employees share organization/team effects; unconditional inference can be more uncertain than the scalar formula suggests. Synthetic conditional independence is not validation for real healthcare sampling. |\n| Repeated waves | Each year separately, same employees across years | No within-year fivefold N inflation, but findings across waves are correlated; persistence is not independent replication. |\n| Multiple pairs | 78 Fisher tests without correction, expressly required by v2 §4.6 | Exploratory output can be large. Diagnostic correction is not approval to alter the detector. |\n| Practical significance | No delta-r gate | A qualified contrast need not merit a different action. Descriptive bins cannot decide this. |\n| Direction / causation | Positive/negative delta only compares association strength | Weaker/stronger is not bad/good; correlation and between-correlation differences do not show causation. |\n| Sample size | Larger n reduces Fisher SE | Significant does not mean large. Benchmark is large, but team sample uncertainty remains material. |\n| Connected logic | Every score must pass Welch with consistent direction and all edges strictly >.75 | High Unique volume with few Connected findings is possible and is not itself a classification defect. |\n\nThe audit establishes deterministic numerical behavior under existing rules. It does not establish real-world predictive validity, causal effects, clinical benchmarks, formal calibration or whether each finding is actionable. These require external evidence/design choices.\n",
    "## 9. Managerial workflow and separated recommendations\n",
    "| Area | Evidence-based recommendation for review only | Approval implications |\n| --- | --- | --- |\n| Statistical methodology | Keep the current published detector while the professor/team reviews multiplicity, the correction family and the pooled-benchmark estimand. If considering adjustment, compare sensitivity and lost effects, not count reduction alone; evaluate calibration under the intended ordinal/clustered design. | Any correction, new practical gate, uncertainty model or benchmark estimand changes v2 methodology and needs explicit approval. |\n| Synthetic generation | Do not generate V4 to hide a high-output detector. First agree what population/covariance heterogeneity is credible. Distinguish structural realism from demonstration coverage; never tune seeds or benchmark to force count targets. | Further generation/activation needs authorization. No seed or dataset changed here. |\n| Detection prioritization | Conceptually separate all qualified evidence from a transparent review ordering using effect/context/uncertainty and already-reviewed information. Keep the complete inventory accessible and explain why an item is prioritized. Avoid arbitrary caps, automatic merging or undisclosed suppression. | Ranking/prioritization that changes the intended manager experience requires approval; no ranking policy is implemented. |\n| UI and progress | Clearly distinguish tracked pair findings from genuinely independent business issues. Explore a separate question/theme investigation layer that links to, rather than erases, underlying finding IDs; preserve independent completion and history unless explicitly changed. | Changing progress denominators or auto-completing overlapping relationships would conflict with confirmed decisions without approval. |\n\nConceptually IQ12 can preserve (1) every statistical qualification, (2) a justified, explainable managerial review order, and (3) questions/themes already investigated. These are different records. A reviewed question must not silently mark every relationship addressed. An optional theme layer cannot be inferred automatically as ground truth from shared nodes alone. No UI, grouping or progress change was made.\n",
    "## 10. Recommended next steps, ranked\n\n1. **Review this evidence with the professor before changing data.** Confirm that 41 pair findings do not mean 41 independent managerial problems; agree the intended pooled-benchmark comparison and exploratory role.\n2. **Decide whether the statistical policy itself needs review.** v2 explicitly says no correction, so any adjusted production detector needs a deliberate methodological amendment, a defined family and calibration/uncertainty validation. Keep the diagnostic outputs separate.\n3. **Agree transparent prioritization and investigation semantics.** Preserve the complete evidence inventory and historical IDs; decide whether review order or a linked theme layer improves cognitive burden without hiding valid findings or transferring completion.\n4. **Only then review generation assumptions.** Assess plausible within-team versus pooled covariance and engagement distributions independently of desired counts. No V4 or benchmark tuning until approved.\n5. **Test any subsequently approved change end to end.** Validate numerical qualification separately from visibility/progress, and test historical record isolation before activating any different dataset.\n",
    "## 11. Reproducibility, outputs and validation\n\nRun from the project root:\n\n```sh\nPYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/audit_statistical_detection.py\n```\n\nThe script refuses to overwrite an existing report/output folder. It never initializes an application Store, writes SQLite, generates survey data, calls Azure, patches an application global, or changes an official rule. It loads CSVs directly through the existing repository, calculates with current production formulas, and uses separate in-memory remapping only for explicitly hypothetical corrected displays. Existing files are fingerprinted and history tables checked via read-only SQLite before/after; raw notes or credentials are never exported.\n\nValidation: **165 current dataset/team/year contexts** recalculated and reconciled with all 165 prior .75 scenario counts; **12,870 Fisher pairs** independently reconstructed; BH checked against SciPy in all 183 local/year/global families (165+15+3); full-family nonmissing p-values and adjusted-p monotonic bounds checked. Independent display/progress invariants were checked across all 165 inventories (contained pairs, Connected precedence, Score coverage, unique IDs and independent progress). Known-value, tied/zero/one/single-p and permutation checks passed for corrections. The audit does not claim new browser/live integration tests: frontend and AI are unchanged. Preservation counts and output SHA256 values are recorded in `verification.json`.\n\nSupporting files under `analysis/statistical_detection_audit/`:\n\n- [All pair tests and every adjusted p](../analysis/statistical_detection_audit/all_pair_tests.csv) — 12,870 rows, full precision.\n- [All 165 context summaries](../analysis/statistical_detection_audit/all_contexts.csv) — raw/displayed counts, deltas, correction scenarios and progress.\n- [All correction families](../analysis/statistical_detection_audit/correction_families.csv).\n- [Original Nursing all 78 tests](../analysis/statistical_detection_audit/nursing_2026_all78.csv).\n- [Complete Nursing 41, effect-size order](../analysis/statistical_detection_audit/nursing_2026_by_delta.csv).\n- [Complete Nursing 41, significance order](../analysis/statistical_detection_audit/nursing_2026_by_significance.csv).\n- [Question overlaps](../analysis/statistical_detection_audit/nursing_2026_question_overlap.csv).\n- [Preservation and verification evidence](../analysis/statistical_detection_audit/verification.json).\n- Reproducible source: `scripts/audit_statistical_detection.py`.\n\n**Stopped after analysis. No existing data, statistical rule, application behavior, notes/progress, SQLite history, GWU/RAG configuration, GitHub or Render state was changed.**\n"]
    path.write_text("\n".join(blocks))


if __name__ == "__main__":
    run()

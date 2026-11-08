"""Generate inactive V3 from scratch, compare real results, never activate it."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT)]

import numpy as np
import pandas as pd
import scipy
from iq12 import analytics
from data_generation.ordinal_v3 import export, generate, load_structure, IDENTIFIERS
from data_generation.varied_correlations import load_tables
from data_generation.candidate_analysis import (
    analyze_dataset, aggregate, correlation_rows, descriptive_tables, CandidateRepository)
from data_generation.v3_analysis import (
    protected_hashes, history_hashes, correlation_summaries, engagement_realism,
    concentration, trio_overlap, identity_comparison)
from scripts.analyze_synthetic_candidate import markdown


def run(destination):
    destination = Path(destination).resolve()
    allowed = (ROOT / "data_generation/willowmere/candidates").resolve()
    if not destination.is_relative_to(allowed) or destination == allowed:
        raise ValueError("Use a new candidate subdirectory, never the active dataset")
    if destination.exists():
        raise FileExistsError("Existing experiment will not be overwritten")
    protected = protected_hashes(ROOT)
    history = history_hashes(ROOT / "runtime/iq12.sqlite3")
    source = ROOT / "data_generation/willowmere/outputs"
    # Fresh synthesis completes BEFORE the comparison phase reads old Q00–Q12.
    v3, manifest = export(source, destination)
    repeated, _, _ = generate(load_structure(source))
    for name, table in repeated.items():
        assert table.to_csv(index=False).encode() == (destination / "outputs" / f"{name}.csv").read_bytes()
    print("V3: 65,000 fresh ordinal scores generated; byte-for-byte reproduction passed.", flush=True)
    datasets = {"Original":load_tables(source),
                "V2":load_tables(ROOT / "data_generation/willowmere/candidates/varied_correlations_v2/outputs"), "V3":v3}
    benchmark = load_tables(ROOT / "data_generation/benchmark/outputs")["synthetic_engagement"]
    count_parts, corr_parts, question_parts, level_parts, trio_parts = [], [], [], [], []
    employee_parts, persistence_parts, qualities, findings = [], [], [], []
    for label, tables in datasets.items():
        thresholds = (.7,.725,.75) if label == "V3" else (.75,)
        rows, items, trios = analyze_dataset(label, tables, benchmark, thresholds)
        count_parts.append(rows); findings.extend(items); trio_parts.append(trios)
        corr_parts.append(correlation_rows(label, tables))
        questions, levels = descriptive_tables(label, tables)
        question_parts.append(questions); level_parts.append(levels)
        employees, persistence, quality = engagement_realism(label, tables)
        employee_parts.append(employees); persistence_parts.append(persistence); qualities.append(quality)
        print(label, "statistical analysis complete", flush=True)
    counts = pd.concat(count_parts, ignore_index=True)
    correlations = pd.concat(corr_parts, ignore_index=True)
    questions = pd.concat(question_parts, ignore_index=True)
    levels = pd.concat(level_parts, ignore_index=True)
    summary = aggregate(counts, ["dataset", "threshold_exclusive"])
    team_counts = aggregate(counts, ["dataset", "threshold_exclusive", "team_id", "team"])
    distributions = correlation_summaries(correlations)
    trio_concentration = concentration(counts)
    overlaps = trio_overlap(findings)
    identity = identity_comparison(findings)
    out = destination / "analysis"
    out.mkdir()
    outputs = {"organization_counts":summary, "team_counts":team_counts, "team_year_counts":counts,
               "year_counts":aggregate(counts,["dataset","threshold_exclusive","year"]),
               "correlations":correlations, "correlation_distributions":distributions,
               "question_summaries":questions, "engagement_levels":levels,
               "employee_engagement_scores":pd.concat(employee_parts,ignore_index=True),
               "employee_persistence":pd.concat(persistence_parts,ignore_index=True),
               "displayed_trios":pd.concat(trio_parts,ignore_index=True),
               "trio_concentration":trio_concentration, "trio_overlap":overlaps,
               "detection_identity_comparison":identity}
    for name, data in outputs.items():
        data.to_csv(out / f"{name}.csv", index=False)
    with (out / "qualifying_findings.jsonl").open("w") as f:
        for item in findings:
            f.write(json.dumps(item)+"\n")
    pd.testing.assert_frame_equal(datasets["Original"]["synthetic_engagement"][IDENTIFIERS], v3["synthetic_engagement"][IDENTIFIERS])
    input_checks = {}
    for label in ("Original", "V2"):
        old = datasets[label]["synthetic_engagement"]
        new = v3["synthetic_engagement"]
        pd.testing.assert_frame_equal(old[IDENTIFIERS],new[IDENTIFIERS])
        input_checks[label] = {"coincidentally_equal_response_percent":float(100*(old.iloc[:,4:].to_numpy() == new.iloc[:,4:].to_numpy()).mean()),
                              "changed_question_means":int((old.iloc[:,4:].mean() != new.iloc[:,4:].mean()).sum()),
                              "changed_team_year_question_frequency_distributions":sum(
                                  not np.array_equal(np.sort(g[q]),np.sort(new[(new.team_id == team)&(new.survey_year == year)][q]))
                                  for (team,year),g in old.groupby(["team_id","survey_year"]) for q in new.columns[4:])}
    # Exercise the actual repository's fixed-.75 path, with no global path switch.
    repo = CandidateRepository(destination / "outputs")
    for team in repo.teams:
        for year in range(2022,2027):
            result = repo.analysis(team["team_id"],year)
            reported = counts[
                (counts.dataset == "V3") & (counts.threshold_exclusive == .75) & (counts.team_id == team["team_id"]) & (counts.year == year)].iloc[0]
            assert sum(i["displayed"] for i in result["inventory"]) == reported.retained_total
    assert analytics.QUALIFICATION_POLICY.connected_r_min_exclusive == .75 and analytics.ALPHA == .05
    assert all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest for name,digest in protected.items())
    assert history_hashes(ROOT / "runtime/iq12.sqlite3") == history
    report = {"candidate":"varied_correlations_v3", "active":False, "seed":manifest["config"]["seed"],
              "newly_generated_response_cells":65000, "reproduction":"byte-for-byte passed", "input_checks":input_checks,
              "realism":qualities, "official_alpha":.05, "official_connected_r_exclusive":.75,
              "analysis_scenarios":[.7,.725,.75], "statistical_source_sha256":protected["backend/iq12/analytics.py"],
              "protected_file_count":len(protected), "protected_files_sha256":protected,
              "original_sqlite_non_session_tables_sha256":history, "all_protected_files_and_history_unchanged":True,
              "software":{"numpy":np.__version__,"pandas":pd.__version__,"scipy":scipy.__version__},
              "live_gwu_requests":0, "official_detection_scope":"55 separately calculated team/year contexts; unchanged same-year benchmark",
              "isolated_repository_analysis":"all 55 contexts match reported default counts"}
    (out / "SUMMARY.json").write_text(json.dumps(report,indent=2)+"\n")
    metrics = [("Score Difference","displayed_score_difference"),("Unique Relationship","displayed_unique_relationship"),
               ("Connected Strength","displayed_connected_strength"),("Connected Weakness","displayed_connected_weakness"),
               ("Two-node relationships","two_node_detections"),("Three-node relationships","three_node_detections"),
               ("Total retained detections","retained_total"),("Distinct progress items","distinct_progress_items")]
    table_a = [summary[(summary.dataset == "V3") & (summary.threshold_exclusive == t)].iloc[0] for t in (.7,.725,.75)]
    table_b = [summary[(summary.dataset == label) & (summary.threshold_exclusive == .75)].iloc[0] for label in datasets]
    text = ["# V3 generated-results appendix", "", "Inactive candidate. Types and size totals overlap; do not add them together.", "",
            "## Table A — V3 retained findings by strict Connected r cutoff", "",
            markdown(["Detection","r > .70","r > .725","r > .75"],[(name,*[int(r[k]) for r in table_a]) for name,k in metrics]), "",
            "## Table B — Original, V2, V3 at official r > .75", "",
            markdown(["Detection","Original","V2","V3"],[(name,*[int(r[k]) for r in table_b]) for name,k in metrics]), "",
            "## All team aggregate counts", "",
            markdown(["Dataset","Threshold","Team","Score","Unique","Strength","Weakness","2-node","3-node","Retained","Progress"],
                     [(r.dataset,r.threshold_exclusive,r.team,r.displayed_score_difference,r.displayed_unique_relationship,r.displayed_connected_strength,r.displayed_connected_weakness,r.two_node_detections,r.three_node_detections,r.retained_total,r.distinct_progress_items) for r in team_counts.itertuples()]), "",
            "## All 55 team/year contexts per scenario", "",
            markdown(["Dataset","Threshold","Team","Year","Score","Unique","Strength","Weakness","2-node","3-node","Retained","Progress","Qs without relationships"],
                     [(r.dataset,r.threshold_exclusive,r.team,r.year,r.displayed_score_difference,r.displayed_unique_relationship,r.displayed_connected_strength,r.displayed_connected_weakness,r.two_node_detections,r.three_node_detections,r.retained_total,r.distinct_progress_items,r.zero_relationship_questions) for r in counts.itertuples()]), "",
            "## Trio concentration", "", markdown(list(trio_concentration),trio_concentration.values.tolist()), "",
            "## Dataset-ID overlap — same ID does not mean unchanged evidence", "",markdown(list(identity),identity.values.tolist())]
    (out / "RESULTS.md").write_text("\n".join(text)+"\n")
    print(summary.to_string(index=False),flush=True)
    print(distributions[distributions.scope.isin(["all_55_team_year_contexts","pooled_all_waves_diagnostic"])][[
        "dataset","scope","minimum","median","mean","maximum","std_population","percent_040_to_085","percent_070_to_080"]].to_string(index=False),flush=True)
    print("V3 experiment complete; active data, SQLite and application remain unchanged.",flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination",type=Path,default=ROOT / "data_generation/willowmere/candidates/varied_correlations_v3")
    run(parser.parse_args().destination)

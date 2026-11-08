"""Generate ONE inactive candidate and report real threshold sensitivity, offline.

Refuses to overwrite an existing experiment. Never activates data or touches SQLite.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT)]

import numpy as np
import pandas as pd
from iq12 import analytics
from data_generation.varied_correlations import export_candidate, load_tables, CONFIG, SHARED_CONFIG
from data_generation.candidate_analysis import (
    analyze_dataset, correlation_rows, distribution, aggregate, descriptive_tables, CandidateRepository, BIN_LABELS)


def markdown(headers, rows):
    return "\n".join(["| " + " | ".join(map(str, headers)) + " |",
                      "| " + " | ".join(["---"] * len(headers)) + " |"] +
                     ["| " + " | ".join(str(x) for x in row) + " |" for row in rows])


def run(destination, config=CONFIG):
    destination = Path(destination).resolve()
    allowed = (ROOT / "data_generation/willowmere/candidates").resolve()
    if not destination.is_relative_to(allowed) or destination == allowed:
        raise ValueError("Experiments must use a separate folder beneath data_generation/willowmere/candidates")
    if destination.exists():
        raise FileExistsError("Existing experiment preserved; choose a new destination")
    protected = list((ROOT / "data_generation/willowmere/outputs").glob("*.csv")) + list((ROOT / "data_generation/benchmark/outputs").glob("*.csv"))
    protected += [ROOT / p for p in ["data_generation/generator.py", "data_generation/willowmere/generate.ipynb",
                  "data_generation/benchmark/generate.ipynb", "data_generation/MANIFEST.json",
                  "backend/iq12/analytics.py", "backend/iq12/data.py", "backend/iq12/contracts.py", "backend/iq12/config.py"]]
    hashes = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    baseline = load_tables(ROOT / "data_generation/willowmere/outputs")
    reference = load_tables(ROOT / "data_generation/benchmark/outputs")
    # Establish the entire baseline before writing candidate responses.
    baseline_counts, baseline_findings, baseline_trios = analyze_dataset("baseline", baseline, reference["synthetic_engagement"])
    baseline_correlations = correlation_rows("baseline", baseline)
    baseline_summary = distribution(baseline_correlations.query("scope == 'team_year'").r)
    print("Baseline established:", json.dumps(baseline_summary), flush=True)
    candidate, manifest = export_candidate(ROOT / "data_generation/willowmere/outputs", destination, config)
    candidate_counts, candidate_findings, candidate_trios = analyze_dataset("candidate", candidate, reference["synthetic_engagement"])
    candidate_correlations = correlation_rows("candidate", candidate)
    rows = pd.concat([baseline_counts, candidate_counts], ignore_index=True)
    correlations = pd.concat([baseline_correlations, candidate_correlations], ignore_index=True)
    overall = aggregate(rows, ["dataset", "threshold_exclusive"])
    by_team = aggregate(rows, ["dataset", "threshold_exclusive", "team_id", "team"])
    by_year = aggregate(rows, ["dataset", "threshold_exclusive", "year"])
    by_scope = {label:{scope:distribution(group.r) for scope,group in correlations[correlations.dataset == label].groupby("scope")}
                for label in ("baseline", "candidate")}
    marginal_columns = ["team_id", "survey_year"] + [f"Q{i:02}" for i in range(13)]
    for team in baseline["teams"].team_id:
        for year in range(2022, 2027):
            x = baseline["synthetic_engagement"].query("team_id == @team and survey_year == @year")
            y = candidate["synthetic_engagement"].query("team_id == @team and survey_year == @year")
            for question in marginal_columns[2:]:
                assert np.array_equal(np.sort(x[question]), np.sort(y[question]))
    # This exact equality is a substantive control, not a detection-count target.
    for threshold in (.7, .725, .75):
        b = baseline_counts[baseline_counts.threshold_exclusive == threshold]
        c = candidate_counts[candidate_counts.threshold_exclusive == threshold]
        assert np.array_equal(b.displayed_score_difference, c.displayed_score_difference)
    repo = CandidateRepository(destination / "outputs")
    sample = repo.analysis(repo.teams[0]["team_id"], 2026)
    assert sample["qualification_policy"]["connected_r_min_exclusive"] == .75
    assert repo.score_summary("all", 2026)["respondents"] == 1000
    boundary_matches = {str(t):int(np.isclose(correlations.r.to_numpy(), t, rtol=0, atol=0).sum()) for t in (.7, .725, .75)}
    assert analytics.QUALIFICATION_POLICY.connected_r_min_exclusive == .75
    assert all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest for name,digest in hashes.items())
    output = destination / "analysis"
    output.mkdir()
    for name, table in {"team_year_counts":rows, "team_counts":by_team, "organization_counts":overall,
                        "year_counts":by_year, "correlations":correlations,
                        "displayed_trios":pd.concat([baseline_trios, candidate_trios], ignore_index=True)}.items():
        table.to_csv(output / f"{name}.csv", index=False)
    descriptions = [descriptive_tables(label, tables) for label,tables in (("baseline",baseline),("candidate",candidate))]
    pd.concat([d[0] for d in descriptions]).to_csv(output / "question_summaries.csv", index=False)
    pd.concat([d[1] for d in descriptions]).to_csv(output / "engagement_levels.csv", index=False)
    distributions = []
    for keys, group in correlations.groupby(["dataset", "scope", "team_id", "year"]):
        d = distribution(group.r)
        distributions.append(dict(zip(["dataset", "scope", "team_id", "year"], keys)) | {k:v for k,v in d.items() if k != "bins"} | d["bins"])
    pd.DataFrame(distributions).to_csv(output / "correlation_distributions.csv", index=False)
    with (output / "qualifying_findings.jsonl").open("w") as f:
        for item in baseline_findings + candidate_findings:
            f.write(json.dumps(item) + "\n")
    manifest.update({"baseline_before_generation":baseline_summary, "distribution_by_scope":by_scope,
                     "threshold_boundary_equalities":boundary_matches,
                     "protected_files_unchanged":hashes, "isolated_repository_load":"passed",
                     "scenarios":"strict r > threshold; only Connected edge gate varies; alpha fixed .05",
                     "numeric_library_versions":{"numpy":np.__version__, "pandas":pd.__version__}})
    (output / "SUMMARY.json").write_text(json.dumps(manifest, indent=2) + "\n")

    report = ["# More Varied Correlations — candidate analysis", "",
              "**Inactive candidate; no active data, benchmark, application threshold, historical record or AI workflow changed.**", "",
              "## Scope and conventions", "",
              "Official counts sum 55 separately calculated team/year analyses (11 teams × 2022–2026). Repeated employees and shared benchmark samples mean these contexts are not mutually independent studies. Each compares its team with the existing same-year pooled healthcare benchmark. They are not detections from a pooled Willowmere population. Thresholds use the unchanged strict `r > threshold` gate, despite `≥` in the request's table headings; exact-boundary observations: " + json.dumps(boundary_matches) + ".", "",
              "Counts below are **retained/displayed**; qualifying raw pairs/trios and suppression details are separate columns in the CSVs/JSONL. Score Difference is a one-node finding; two-node totals include Unique plus displayed Connected pairs; three-node totals include displayed Connected trios. Type totals and size totals overlap and must not be added together.", "",
              "## Table A — Baseline versus candidate at r > 0.75", ""]
    metrics = [("Score Difference","displayed_score_difference"), ("Unique Relationship","displayed_unique_relationship"),
               ("Connected Strength","displayed_connected_strength"), ("Connected Weakness","displayed_connected_weakness"),
               ("Two-node detections","two_node_detections"), ("Three-node detections","three_node_detections"),
               ("Total retained detections","retained_total"), ("Distinct progress items","distinct_progress_items")]
    b = overall.query("dataset == 'baseline' and threshold_exclusive == .75").iloc[0]
    c = overall.query("dataset == 'candidate' and threshold_exclusive == .75").iloc[0]
    report += [markdown(["Finding","Baseline","Candidate","Change"], [(name,int(b[key]),int(c[key]),int(c[key]-b[key])) for name,key in metrics]), "",
               "## Table B — Candidate by hypothetical Connected threshold", ""]
    scenarios = [overall[(overall.dataset == "candidate") & (overall.threshold_exclusive == t)].iloc[0] for t in (.7,.725,.75)]
    report += [markdown(["Finding","r > 0.70","r > 0.725","r > 0.75"], [(name,*[int(row[key]) for row in scenarios]) for name,key in metrics]), "",
               "## Raw qualifying Connected pairs and trios", "",
               markdown(["Dataset","Threshold","Strength pairs","Strength trios","Weakness pairs","Weakness trios"],
                        [(r.dataset,r.threshold_exclusive,r.raw_connected_strength_pairs,r.raw_connected_strength_trios,r.raw_connected_weakness_pairs,r.raw_connected_weakness_trios) for r in overall.itertuples()]), "",
               "## Table C — Within-team/year correlation distribution", "",
               "Denominator: 4,290 finite coefficients per dataset (55 contexts × 78 unordered Q00–Q12 pairs), equal weight per pair/context, excluding diagonal and symmetric duplicates. Negative r is included in r < .40 and reported separately, not added again. Standard deviation uses ddof=0.", ""]
    db, dc = (by_scope[label]["team_year"] for label in ("baseline","candidate"))
    report += [markdown(["Interval","Baseline n (%)","Candidate n (%)"], [(label, f"{db['bins'][label]} ({100*db['bins'][label]/db['n']:.2f}%)", f"{dc['bins'][label]} ({100*dc['bins'][label]/dc['n']:.2f}%)") for label in BIN_LABELS]), "",
               markdown(["Statistic","Baseline","Candidate"],[(key,f"{db[key]:.6f}",f"{dc[key]:.6f}") for key in ("minimum","median","mean","maximum","std_population","negative_count","percent_070_to_080","percent_040_to_085")]), "",
               "## Pooled organization correlations — diagnostic only", "",
               "`correlations.csv` separates 78 pooled-employee coefficients per year (1,000 employees; 390 coefficients across five years) from 78 all-wave coefficients (5,000 records from the same 1,000 people). These are descriptive, not additional official detections or independent-sample tests. Differences from within-team values can reflect between-team mean differences and repeated employees.", "",
               markdown(["Dataset","Scope","n coefficients","Min","Median","Mean","Max","SD"],
                        [(label,scope,d['n'],f"{d['minimum']:.4f}",f"{d['median']:.4f}",f"{d['mean']:.4f}",f"{d['maximum']:.4f}",f"{d['std_population']:.4f}") for label,scopes in by_scope.items() for scope,d in scopes.items() if scope != 'team_year']), "",
               "## Per-team totals across five years", "",
               markdown(["Dataset","Threshold","Team","Score","Unique","Strength","Weakness","2-node","3-node","Retained","Progress"],
                        [(r.dataset,r.threshold_exclusive,r.team,r.displayed_score_difference,r.displayed_unique_relationship,r.displayed_connected_strength,r.displayed_connected_weakness,r.two_node_detections,r.three_node_detections,r.retained_total,r.distinct_progress_items) for r in by_team.itertuples()]), "",
               "## Every team/year — baseline and candidate at every threshold", "",
               markdown(["Dataset","Threshold","Team","Year","Score","Unique","Strength","Weakness","2-node","3-node","Retained","Progress","Qs without relationships"],
                        [(r.dataset,r.threshold_exclusive,r.team,r.year,r.displayed_score_difference,r.displayed_unique_relationship,r.displayed_connected_strength,r.displayed_connected_weakness,r.two_node_detections,r.three_node_detections,r.retained_total,r.distinct_progress_items,r.zero_relationship_questions) for r in rows.itertuples()]), "",
               "## Audit files", "",
               "CSV files provide counts by organization (sum of team analyses), team, year and all 55 contexts for each dataset/threshold; raw/displayed Connected pairs and trios are separate. `displayed_trios.csv` lists every retained trio's exact questions and weakest edge. `qualifying_findings.jsonl` preserves qualification evidence, hidden findings, reasons and independent progress metadata. `correlations.csv` contains every coefficient and scope; `correlation_distributions.csv` contains each context's bins/statistics. `SUMMARY.json` records seed/configuration, source hashes and preservation checks.", "",
               "No minimum detection count was used to accept/reject or adjust this candidate. Each model uses one prospectively specified synthesis draw, not a seed search. The shared-loading revision addresses descriptive pooling attenuation, not detection counts. Approval is required before any candidate activation or threshold change."]
    (output / "REPORT.md").write_text("\n".join(report) + "\n")
    print("Candidate complete and inactive:", destination, flush=True)
    print(overall.to_string(index=False), flush=True)
    print("Candidate correlations:", json.dumps(dc), flush=True)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=ROOT / "data_generation/willowmere/candidates/varied_correlations_v1")
    parser.add_argument("--model", choices=["team", "shared"], default="team")
    args = parser.parse_args()
    run(args.destination, SHARED_CONFIG if args.model == "shared" else CONFIG)

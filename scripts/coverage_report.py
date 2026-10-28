"""Descriptive V2 downstream QA: no target, calibration, generation or API calls."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT)]
from iq12.analytics import DETECTION_TYPES, QUALIFICATION_POLICY
from iq12.config import QUESTIONS
from iq12.data import DataRepository


def build_report(repo=None):
    repo = repo if repo is not None else DataRepository()
    runs = []
    for team in repo.teams:
        for year in range(2022, 2027):
            analysis = repo.analysis(team["team_id"], year)
            inventory = analysis["inventory"]
            # Presentation and progress are separate from statistical qualification.
            visible = [i for i in inventory if i["displayed"]]
            runs.append({
                "team": team["team_name"], "team_id": team["team_id"], "year": year,
                "alpha": analysis["alpha"], "raw_detection_records": len(inventory),
                "counts": analysis["coverage"], "counts_by_question_and_type": analysis["coverage_by_type"],
                "types": {kind: sum(i["type"] == kind for i in inventory) for kind in DETECTION_TYPES},
                "zero_detection_questions": analysis["zero_detection_questions"],
                "current_display_records": len(visible),
                "displayed_types": {kind: sum(i["type"] == kind for i in visible) for kind in DETECTION_TYPES},
                "current_display_counts": {q: sum(q in i["questions"] for i in visible) for q in QUESTIONS},
                "distinct_progress_items": sum(i["counts_toward_progress"] for i in inventory),
                "progress_counts": {
                    q: sum(i["counts_toward_progress"] and q in i["questions"] for i in inventory) for q in QUESTIONS
                },
            })
    distribution = Counter(count for run in runs for count in run["counts"].values())
    return {
        "qualification_policy": QUALIFICATION_POLICY.model_dump(),
        "coverage_target": None, "data_regenerated": False,
        "presentation_status": "Approved v2 display and independent progress rules active.",
        "summary": {
            "team_years": len(runs), "question_team_year_cells": len(runs) * len(QUESTIONS),
            "raw_detection_records": sum(r["raw_detection_records"] for r in runs),
            "types": {kind: sum(r["types"][kind] for r in runs) for kind in DETECTION_TYPES},
            "zero_detection_cells": sum(len(r["zero_detection_questions"]) for r in runs),
            "runs_with_zero_detection_questions": sum(bool(r["zero_detection_questions"]) for r in runs),
            "runs_with_no_detections": sum(r["raw_detection_records"] == 0 for r in runs),
            "question_count_distribution": dict(sorted(distribution.items())),
            "current_display_records": sum(r["current_display_records"] for r in runs),
            "distinct_progress_items": sum(r["distinct_progress_items"] for r in runs),
        },
        "runs": runs,
    }


def write_report(report, output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Preserve previous QA evidence instead of silently overwriting it.
    with output.open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "runtime/coverage-v2-phase3.json")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists; choose a new --output path to preserve the previous report.")
    report = build_report()
    write_report(report, args.output)
    print(json.dumps(report["summary"]))

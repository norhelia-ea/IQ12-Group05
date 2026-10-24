"""Authorized generation, structural validation and reproducibility verification."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT)]
from data_generation.generator import export, generate, write_notebooks

write_notebooks(ROOT)
reports = []
for kind in ["willowmere", "benchmark"]:
    folder = ROOT / "data_generation" / kind / "outputs"
    report = export(kind, folder)
    second = generate(kind)
    for name, frame in second.items():
        expected = frame.to_csv(index=False).encode()
        actual = (folder / f"{name}.csv").read_bytes()
        assert expected == actual, "Reproducibility failed"
    report["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob("*.csv")}
    reports.append(report)
    print(kind, report["employees"], "employees;", report["rows"], "rows; reproducibility passed")
(ROOT / "runtime").mkdir(exist_ok=True)
(ROOT / "runtime/data-validation.json").write_text(json.dumps(reports, indent=2))

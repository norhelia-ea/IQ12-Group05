"""Generation and structural/descriptive checks only. Never imports the detector."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from iq12.config import QUESTIONS, WORDING, HIERARCHY, TEAMS

WILLOWMERE_SEED = 12022026
BENCHMARK_SEED = 22022026
TEAM_SIZES = [220, 130, 125, 85, 75, 65, 80, 55, 45, 60, 60]
BENCHMARK_NAMES = ["Alder Creek", "Briarwood", "Cedar Valley", "Copperleaf", "Elm Harbor", "Fairhaven", "Glenbrook", "Hawthorne", "Juniper Ridge", "Kingswell", "Lakehaven", "Maplecrest", "Northhaven", "Oakridge", "Pinebridge", "Riverstone", "Silverbrook", "Stonehaven", "Westbrook", "Woodhaven"]


def generate(kind: str) -> dict[str, pd.DataFrame]:
    """Independently sampled multilevel ordinal responses, no named patterns."""
    if kind not in {"willowmere", "benchmark"}:
        raise ValueError("Unknown generation task")
    benchmark = kind == "benchmark"
    rng = np.random.default_rng(BENCHMARK_SEED if benchmark else WILLOWMERE_SEED)
    prefix = "BM" if benchmark else "WH"
    count = 20 if benchmark else 1
    organizations, teams, records = [], [], []
    # Same population assumptions, independent draws; no benchmark calibration.
    population_question_offsets = rng.normal(0, .16, 13)
    for org in range(count):
        oid = f"{prefix}-O{org+1:02d}"
        name = f"{BENCHMARK_NAMES[org]} Health" if benchmark else "Willowmere Health"
        organizations.append((oid, name, "Healthcare"))
        size = int(rng.integers(800, 1201)) if benchmark else 1000
        if benchmark:
            shares = rng.dirichlet(np.array(TEAM_SIZES) * .6)
            remaining = size - 11 * 20
            allocation = rng.multinomial(remaining, shares) + 20
        else:
            allocation = np.array(TEAM_SIZES)
        org_offset = rng.normal(0, .12, 13)
        for team, n in enumerate(allocation):
            tid = f"{oid}-T{team+1:02d}"
            teams.append((tid, TEAMS[team], oid))
            ids = [f"{tid}-R{i+1:04d}" for i in range(n)]
            baseline_ages = np.clip(np.rint(rng.normal(40, 11, n)), 18, 66).astype(int)
            employee_factors = rng.normal(size=(n, 2))
            persistent_item_effect = rng.normal(0, .20, (n, 13))
            # Exchangeable question loadings, not a hierarchy mapping or planted pairs.
            loadings = np.column_stack([rng.uniform(.8, 1.2, 13), rng.normal(0, .25, 13)])
            team_offset = rng.normal(0, .28, 13)
            trend = rng.normal(.015, .035, 13)
            for year in range(2022, 2027):
                factors = .82 * employee_factors + .38 * rng.normal(size=(n, 2))
                latent = (factors @ loadings.T + persistent_item_effect
                          + population_question_offsets + org_offset + team_offset
                          + (year - 2022) * trend + rng.normal(0, .10, 13)
                          + rng.normal(0, .48, (n, 13)) + .35)
                values = np.digitize(latent, [-1.35, -.45, .35, 1.20]) + 1
                frame = pd.DataFrame(values, columns=QUESTIONS)
                frame.insert(0, "survey_year", year)
                frame.insert(0, "team_id", tid)
                frame.insert(0, "respondent_id", ids)
                frame.insert(0, "organization_id", oid)
                if benchmark:
                    frame.insert(4, "age", baseline_ages + year - 2022)
                records.append(frame)
    return {
        "organizations": pd.DataFrame(organizations, columns=["organization_id", "organization_name", "industry"]),
        "teams": pd.DataFrame(teams, columns=["team_id", "team_name", "organization_id"]),
        "questions": pd.DataFrame(zip(QUESTIONS, WORDING, HIERARCHY), columns=["question_id", "question_text", "hierarchy_level"]),
        "synthetic_engagement": pd.concat(records, ignore_index=True),
    }


def validate(tables: dict[str, pd.DataFrame], kind: str) -> dict:
    organizations, teams, questions, survey = (tables[k] for k in ["organizations", "teams", "questions", "synthetic_engagement"])
    benchmark = kind == "benchmark"
    expected_columns = ["organization_id", "respondent_id", "team_id", "survey_year"] + (["age"] if benchmark else []) + QUESTIONS
    assert set(tables) == {"organizations", "teams", "questions", "synthetic_engagement"}
    assert list(organizations) == ["organization_id", "organization_name", "industry"]
    assert list(teams) == ["team_id", "team_name", "organization_id"]
    assert list(questions) == ["question_id", "question_text", "hierarchy_level"]
    assert list(survey) == expected_columns
    assert len(organizations) == (20 if benchmark else 1)
    assert organizations.organization_id.is_unique and teams.team_id.is_unique
    assert teams.groupby("organization_id").size().eq(11).all()
    assert set(teams.team_name) == set(TEAMS)
    assert set(survey.survey_year) == set(range(2022, 2027))
    assert not survey.duplicated(["respondent_id", "survey_year"]).any()
    assert survey.groupby("respondent_id").size().eq(5).all()
    assert survey.groupby("respondent_id").team_id.nunique().eq(1).all()
    assert survey.groupby("respondent_id").organization_id.nunique().eq(1).all()
    assert all(not x.isna().any().any() for x in tables.values())
    assert survey[QUESTIONS].isin(range(1, 6)).all().all()
    assert all(pd.api.types.is_integer_dtype(survey[q]) for q in QUESTIONS)
    assert all(set(survey[q].unique()) == set(range(1, 6)) for q in QUESTIONS)
    assert set(survey.team_id) == set(teams.team_id)
    assert set(survey.organization_id) == set(organizations.organization_id)
    team_org = teams.set_index("team_id").organization_id
    assert survey.team_id.map(team_org).eq(survey.organization_id).all()
    assert list(questions.question_id) == QUESTIONS
    assert list(questions.question_text) == WORDING
    assert list(questions.hierarchy_level) == HIERARCHY
    sizes = survey[survey.survey_year == 2022].groupby("organization_id").size()
    if benchmark:
        assert sizes.between(800, 1200).all()
        assert survey.respondent_id.str.startswith("BM-").all()
        assert survey.groupby("respondent_id").age.nunique().eq(5).all()
    else:
        assert survey.respondent_id.nunique() == 1000 and len(survey) == 5000
        assert survey.respondent_id.str.startswith("WH-").all()
    return {
        "kind": kind, "seed": BENCHMARK_SEED if benchmark else WILLOWMERE_SEED,
        "organizations": len(organizations), "teams": len(teams),
        "employees": survey.respondent_id.nunique(), "rows": len(survey),
        "organization_sizes": {str(k): int(v) for k, v in sizes.items()},
        "category_counts": {q: {str(k): int(v) for k, v in survey[q].value_counts().sort_index().items()} for q in QUESTIONS},
        "annual_means": survey.groupby("survey_year")[QUESTIONS].mean().round(4).to_dict(),
        "validation": "passed",
    }


def export(kind: str, output: Path) -> dict:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Refusing to overwrite generated datasets")
    tables = generate(kind)
    report = validate(tables, kind)
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(output / f"{name}.csv", index=False)
    return report


def write_notebooks(root: Path):
    """Standalone notebooks embed the generator, not a dependency on app imports."""
    source = Path(__file__).read_text()
    source = source[:source.index('\ndef write_notebooks')]
    source = source.replace('from iq12.config import QUESTIONS, WORDING, HIERARCHY, TEAMS',
                            '\n'.join(f'{k} = {v!r}' for k, v in {"QUESTIONS": QUESTIONS, "WORDING": WORDING, "HIERARCHY": HIERARCHY, "TEAMS": TEAMS}.items()))
    for kind in ["willowmere", "benchmark"]:
        folder = root / "data_generation" / kind
        folder.mkdir(parents=True, exist_ok=True)
        sections = [
            ("markdown", f"# {kind.title()} — independent synthetic survey generation\nFixed seed; ordinal latent factors; no detector-driven tuning. Q00 is its own item. Hierarchy is display metadata. Run from this notebook's directory. See docs/ASSUMPTIONS.md for assumptions and limitations."),
            ("markdown", "## 1. Configuration and random seed\nSelf-contained generation and structural validation functions. No application analysis imports."),
            ("code", source + f'\nkind = "{kind}"\nprint("Seed:", BENCHMARK_SEED if kind == "benchmark" else WILLOWMERE_SEED)'),
            ("markdown", "## 2. Organization creation\nThe generator samples the complete independent population once; the following sections inspect each required stage."),
            ("code", 'tables = generate(kind)\ndisplay(tables["organizations"])'),
            ("markdown", "## 3. Team creation"),
            ("code", 'display(tables["teams"])'),
            ("markdown", "## 4. Question metadata"),
            ("code", 'display(tables["questions"])'),
            ("markdown", "## 5. Employee creation\nStable anonymous respondents, fixed organization and team assignments."),
            ("code", 'display(tables["synthetic_engagement"][["organization_id", "respondent_id", "team_id"]].drop_duplicates().groupby(["organization_id", "team_id"]).size().rename("employees"))'),
            ("markdown", "## 6. Survey-year records"),
            ("code", 'display(tables["synthetic_engagement"].groupby("survey_year").size().rename("survey_records"))'),
            ("markdown", "## 7. Synthetic response generation\nThe explicit latent-factor generator in section 1 generates annual ordinal responses with persistent employee, team, question, year and residual variation. No target correlations or named pairs are supplied."),
            ("code", 'display(tables["synthetic_engagement"][QUESTIONS].head())'),
            ("markdown", "## 8. CSV dataset creation\nThe four canonical tables preserve the required column order."),
            ("code", 'for name, frame in tables.items():\n    print(name + ".csv", list(frame.columns), frame.shape)'),
            ("markdown", "## 9. Structural and data-quality validation"),
            ("code", 'summary = validate(tables, kind)\nprint("Structural validation:", summary["validation"])'),
            ("markdown", "## 10. Descriptive summaries\nCounts, category frequencies and averages only. No inferential or detection calculations."),
            ("code", 'print(json.dumps(summary, indent=2))\ndisplay(tables["synthetic_engagement"].groupby("survey_year")[QUESTIONS].mean())'),
            ("markdown", "## 11. CSV export\nExactly four CSVs. Existing outputs are never overwritten."),
            ("code", 'output = Path("outputs")\nif output.exists() and any(output.iterdir()):\n    raise FileExistsError("Existing outputs preserved; choose a separate directory to reproduce.")\noutput.mkdir(exist_ok=True)\nfor name, frame in tables.items():\n    frame.to_csv(output / f"{name}.csv", index=False)'),
        ]
        cells = [{"cell_type": typ, "metadata": {}, "source": text.splitlines(keepends=True), **({"execution_count": None, "outputs": []} if typ == "code" else {})} for typ, text in sections]
        notebook = {"cells": cells, "metadata": {"kernelspec": {"name": "iq12-2", "display_name": "IQ12 2.0 (.venv Python 3.11)", "language": "python"}, "language_info": {"name": "python", "version": "3.11.16"}}, "nbformat": 4, "nbformat_minor": 5}
        (folder / "generate.ipynb").write_text(json.dumps(notebook, indent=1) + "\n")

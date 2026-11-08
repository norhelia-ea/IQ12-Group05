"""Candidate-only generation/analysis checks. No API or active dataset writes."""
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from iq12 import analytics
from iq12.config import ROOT, QUESTIONS
from iq12.storage import Store
from data_generation.varied_correlations import load_tables, generate_candidate, export_candidate, SynthesisConfig, CONFIG, SHARED_CONFIG
from data_generation.candidate_analysis import (
    CandidateRepository, scenario_engine, summarize_inventory, distribution, descriptive_tables)

BASELINE = ROOT / "data_generation/willowmere/outputs"


@pytest.fixture(scope="module", params=[CONFIG, SHARED_CONFIG], ids=["team-specific", "shared-item"])
def candidate(tmp_path_factory, request):
    path = tmp_path_factory.mktemp("correlation-candidate") / "candidate"
    tables, manifest = export_candidate(BASELINE, path, request.param)
    return path, tables, manifest


def test_candidate_reproduces_exactly_preserves_every_marginal_and_roster(candidate):
    path, tables, manifest = candidate
    original = load_tables(BASELINE)
    repeated = generate_candidate(original, SynthesisConfig(**manifest["config"]))
    for name in tables:
        pd.testing.assert_frame_equal(tables[name], repeated[name])
        if name != "synthetic_engagement":
            assert (path / "outputs" / f"{name}.csv").read_bytes() == (BASELINE / f"{name}.csv").read_bytes()
    x, y = original["synthetic_engagement"], tables["synthetic_engagement"]
    pd.testing.assert_frame_equal(x.iloc[:, :4], y.iloc[:, :4])
    assert len(y) == 5000 and y.respondent_id.nunique() == 1000
    assert y[QUESTIONS].isin(range(1, 6)).all().all()
    assert (x.Q00 != y.Q00).any()
    assert not y.Q00.equals(y[QUESTIONS[1:]].mean(axis=1))
    for keys, before in x.groupby(["team_id", "survey_year"]):
        after = y[(y.team_id == keys[0]) & (y.survey_year == keys[1])]
        for q in QUESTIONS:
            assert np.array_equal(np.sort(before[q]), np.sort(after[q]))
    assert manifest["active"] is False and manifest["benchmark_used_for_generation"] is False
    with pytest.raises(FileExistsError):
        export_candidate(BASELINE, path)


@pytest.mark.parametrize("threshold", [.7, .725, .75])
def test_scenarios_use_exact_existing_qualification_and_display_logic(candidate, threshold):
    path, tables, manifest = candidate
    engine = scenario_engine(threshold)
    benchmark = load_tables(ROOT / "data_generation/benchmark/outputs")["synthetic_engagement"]
    for team, year in [("WH-O01-T01",2022), ("WH-O01-T04",2023), ("WH-O01-T02",2026)]:
        x = tables["synthetic_engagement"].query("team_id == @team and survey_year == @year")
        y = benchmark[benchmark.survey_year == year]
        ordinary = analytics.analyze(x, y, team, year)
        actual = engine.analyze(x, y, team, year)
        # Independently enumerate Connected nodes/edges from the existing score evidence.
        matrix = analytics.correlation_matrix(x[QUESTIONS].to_numpy(float))
        expected = set()
        for size in (2,3):
            for indices in combinations(range(13), size):
                score = [ordinary["scores"][QUESTIONS[i]] for i in indices]
                if any(s["p_value"] > .05 for s in score):
                    continue
                if not all(matrix[a,b] > threshold for a,b in combinations(indices,2)):
                    continue
                for kind, positive in (("Connected Strength", True),("Connected Weakness",False)):
                    if all(s["gap"] > 0 if positive else s["gap"] < 0 for s in score):
                        expected.add((kind, tuple(QUESTIONS[i] for i in indices)))
        connected = {(i["type"],tuple(i["questions"])) for i in actual["inventory"] if i["type"].startswith("Connected")}
        assert connected == expected
        for kind in ("Score Difference", "Unique Relationship"):
            assert {i["id"] for i in actual["inventory"] if i["type"] == kind} == {i["id"] for i in ordinary["inventory"] if i["type"] == kind}
        remapped = analytics.map_issues(actual["inventory"])
        assert [(i["id"], i["displayed"], i["progress_id"]) for i in actual["inventory"]] == [(i["id"], i["displayed"], i["progress_id"]) for i in remapped]
        assert summarize_inventory(actual["inventory"])["retained_total"] <= len(actual["inventory"])
    assert analytics.QUALIFICATION_POLICY.connected_r_min_exclusive == .75
    assert analytics.ALPHA == .05


def test_strict_boundaries_and_no_production_policy_mutation():
    original = analytics.QUALIFICATION_POLICY
    for threshold in (.7,.725,.75):
        engine = scenario_engine(threshold)
        assert not engine.connected_qualifies([-.3,-.4], [threshold], False, [.01,.02])
        assert engine.connected_qualifies([-.3,-.4], [threshold+1e-8], False, [.01,.02])
        assert not engine.connected_qualifies([-.3,-.4,-.2], [.8,.8,threshold], False, [.01,.02,.03])
    assert analytics.QUALIFICATION_POLICY is original


def test_distribution_denominator_signed_values_and_inclusive_085():
    result = distribution([-.2,.39,.4,.5,.6,.7,.75,.8,.85,.86,np.nan])
    assert result["n"] == 10 and result["not_evaluable"] == 1
    assert list(result["bins"].values()) == [2,1,1,1,1,1,2,1]
    assert result["negative_count"] == 1 and result["negative_percent"] == 10
    assert sum(result["bins"].values()) == result["n"]


def test_descriptive_composites_exclude_q00_and_keep_original_item_marginals(candidate):
    path, tables, manifest = candidate
    original = load_tables(BASELINE)
    before, old_levels = descriptive_tables("baseline", original)
    after, new_levels = descriptive_tables("candidate", tables)
    pd.testing.assert_frame_equal(before.drop(columns="dataset"), after.drop(columns="dataset"), atol=1e-12)
    assert np.allclose(old_levels.q01_q12_mean, new_levels.q01_q12_mean)
    assert (new_levels[["engaged","not_engaged","actively_disengaged"]].sum(axis=1) == new_levels.respondents).all()
    changed = {k:v.copy() for k,v in tables.items()}
    changed["synthetic_engagement"]["Q00"] = 1
    _, without_satisfaction = descriptive_tables("candidate", changed)
    pd.testing.assert_frame_equal(new_levels, without_satisfaction)


def test_actual_application_routes_can_analyze_candidate_in_isolation(candidate, tmp_path, monkeypatch):
    import iq12.main as main
    path, tables, manifest = candidate
    repo = CandidateRepository(path / "outputs")
    isolated = Store(tmp_path / "candidate-test.sqlite3")
    monkeypatch.setattr(main, "repository", lambda:repo)
    monkeypatch.setattr(main, "store", lambda:isolated)
    def forbidden(*args, **kwargs):
        pytest.fail("Candidate validation must never access Azure")
    monkeypatch.setattr("iq12.ai.client.azure_client", forbidden)
    monkeypatch.setattr("iq12.ai.rag.azure_client", forbidden)
    with TestClient(main.app) as client:
        assert client.post("/api/session", json={"profile":"coordinator"}).status_code == 200
        for year in (2022,2026):
            for team in repo.teams:
                scope = {"team_id":team["team_id"], "year":year}
                response = client.get("/api/analysis", params=scope)
                assert response.status_code == 200
                inventory = response.json()["inventory"]
                assert all(i["id"].startswith(f"{team['team_id']}:{year}:") for i in inventory)
            scores = client.get("/api/scores", params={"team_id":"all","year":year}).json()
            assert scores["respondents"] == 1000
            assert scores["overall"] == pytest.approx(repo.selected("all",year)[QUESTIONS[1:]].mean(axis=1).mean())
    production = ROOT / "runtime/iq12.sqlite3"
    assert (tmp_path / "candidate-test.sqlite3").resolve() != production.resolve()
    # First-time installations intentionally do not ship a production database.
    if production.exists():
        assert not (tmp_path / "candidate-test.sqlite3").samefile(production)

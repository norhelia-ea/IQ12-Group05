"""Inactive candidate synthesis. No detector, benchmark, or API is consulted.

An ordinal Gaussian copula reassigns existing synthetic item category counts to
new employee-level latent ranks. Marginal distributions are preserved exactly;
associations emerge from the documented stochastic model, not fitted r values.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iq12.config import QUESTIONS
from data_generation.generator import validate

TABLES = ("organizations", "teams", "questions", "synthetic_engagement")


@dataclass(frozen=True)
class SynthesisConfig:
    seed: int = 20261106
    general_loading_low: float = .62
    general_loading_high: float = .99
    loading_beta_shape: float = .9
    team_loading_sd: float = .025
    annual_loading_innovation_sd: float = .025
    annual_loading_persistence: float = .6
    secondary_fraction_max: float = .55
    employee_factor_persistence: float = .82
    employee_item_persistence: float = .45
    shared_item_loadings: bool = False
    team_item_loading_sd: float = .045


CONFIG = SynthesisConfig()
SHARED_CONFIG = SynthesisConfig(shared_item_loadings=True)


def load_tables(folder):
    return {name: pd.read_csv(Path(folder) / f"{name}.csv") for name in TABLES}


def generate_candidate(baseline, config=CONFIG):
    """One fixed-seed draw; no search, rejection loop or outcome calibration."""
    validate(baseline, "willowmere")
    result = {name: frame.copy(deep=True) for name, frame in baseline.items()}
    original = baseline["synthetic_engagement"]
    survey = result["synthetic_engagement"]
    shared = None
    if config.shared_item_loadings:
        # Common item measurement properties survive organizational pooling.
        # One fixed, independent RNG stream; no question names/hierarchy enter it.
        global_rng = np.random.default_rng(np.random.SeedSequence([config.seed, 271828]))
        shared = config.general_loading_low + (config.general_loading_high - config.general_loading_low) * global_rng.beta(
            config.loading_beta_shape, config.loading_beta_shape, len(QUESTIONS))
    for ordinal, team_id in enumerate(baseline["teams"].team_id):
        rng = np.random.default_rng(np.random.SeedSequence([config.seed, ordinal]))
        roster = original[(original.team_id == team_id) & (original.survey_year == 2022)].respondent_id.tolist()
        n = len(roster)
        stable_factors = rng.normal(size=(n, 2))
        stable_items = rng.normal(size=(n, len(QUESTIONS)))
        base = (config.general_loading_low + (config.general_loading_high - config.general_loading_low) * rng.beta(
            config.loading_beta_shape, config.loading_beta_shape, len(QUESTIONS)) if shared is None
            else shared + rng.normal(0, config.team_item_loading_sd, len(QUESTIONS)))
        base += rng.normal(0, config.team_loading_sd)
        # Exchangeable questions: hierarchy and named relationships never select loadings.
        secondary_fraction = rng.uniform(-config.secondary_fraction_max, config.secondary_fraction_max, len(QUESTIONS))
        yearly_loading = np.zeros(len(QUESTIONS))
        for year in range(2022, 2027):
            frame = original[(original.team_id == team_id) & (original.survey_year == year)]
            assert frame.respondent_id.tolist() == roster
            yearly_loading = (config.annual_loading_persistence * yearly_loading
                              + rng.normal(0, config.annual_loading_innovation_sd, len(QUESTIONS)))
            general = np.clip(base + yearly_loading, .55, config.general_loading_high)
            secondary = secondary_fraction * np.sqrt(1 - general ** 2)
            residual = np.sqrt(1 - general ** 2 - secondary ** 2)
            factors = (config.employee_factor_persistence * stable_factors
                       + np.sqrt(1 - config.employee_factor_persistence ** 2) * rng.normal(size=(n, 2)))
            item_error = (config.employee_item_persistence * stable_items
                          + np.sqrt(1 - config.employee_item_persistence ** 2) * rng.normal(size=(n, len(QUESTIONS))))
            latent = factors[:, :1] * general + factors[:, 1:] * secondary + item_error * residual
            for column, question in enumerate(QUESTIONS):
                # Q00 gets its own latent score/residual, exactly like a separate item.
                # It is never calculated from Q01–Q12 or their observed answers.
                ranks = np.argsort(latent[:, column], kind="stable")
                responses = np.empty(n, dtype=np.int64)
                responses[ranks] = np.sort(frame[question].to_numpy())
                survey.loc[frame.index, question] = responses
    validate(result, "willowmere")
    return result


def export_candidate(baseline_folder, destination, config=CONFIG):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError("Candidate destination already exists; it will not be overwritten")
    baseline = load_tables(baseline_folder)
    candidate = generate_candidate(baseline, config)
    destination.mkdir(parents=True)
    output = destination / "outputs"
    output.mkdir()
    for name in TABLES:
        if name == "synthetic_engagement":
            candidate[name].to_csv(output / f"{name}.csv", index=False)
        else:
            # Preserve every metadata byte, including the approved hierarchy labels.
            (output / f"{name}.csv").write_bytes((Path(baseline_folder) / f"{name}.csv").read_bytes())
    source_hashes = {name: hashlib.sha256((Path(baseline_folder) / f"{name}.csv").read_bytes()).hexdigest() for name in TABLES}
    manifest = {"candidate": destination.name, "active": False,
                "config": asdict(config), "method": "ordinal Gaussian copula with exact baseline team/year/question category counts",
                "seed_selection": "Fixed once before analysis; no detector-driven parameter or seed search",
                "q00": "Separate latent item with its own residual; excluded from engagement composite as in the application",
                "benchmark_used_for_generation": False, "hierarchy_used_for_loadings": False,
                "baseline_sha256": source_hashes,
                "candidate_sha256": {name: hashlib.sha256((output / f"{name}.csv").read_bytes()).hexdigest() for name in TABLES},
                "software": {"numpy": np.__version__, "pandas": pd.__version__}}
    (destination / "METHODOLOGY.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return candidate, manifest

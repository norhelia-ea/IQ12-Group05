"""Fresh ordinal survey simulation. Old answers and detector outputs are not inputs."""
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iq12.config import QUESTIONS
from data_generation.generator import validate

IDENTIFIERS = ["organization_id", "respondent_id", "team_id", "survey_year"]
METADATA = ("organizations", "teams", "questions")


@dataclass(frozen=True)
class OrdinalV3Config:
    seed: int = 20261107
    factors: int = 3
    shared_variance_low: float = .45
    shared_variance_high: float = .95
    shared_variance_beta: float = .75
    general_share_low: float = .30
    general_share_high: float = .80
    general_share_beta: float = 1.2
    contextual_angle_limit: float = .80
    team_loading_sd: float = .045
    annual_loading_sd: float = .020
    loading_ar: float = .65
    shared_variance_cap: float = .94
    persistent_employee_weight: float = .80
    annual_employee_ar: float = .45
    persistent_item_weight: float = .30
    team_scale_log_sd: float = .12
    item_scale_log_sd: float = .06
    location: float = .30
    question_location_sd: float = .20
    team_location_sd: float = .22
    team_question_location_sd: float = .16
    annual_trend: float = .015
    team_trend_sd: float = .025
    question_trend_sd: float = .015
    team_time_ar: float = .60
    team_time_innovation_sd: float = .070
    question_time_innovation_sd: float = .040
    cutpoints: tuple[float, ...] = (-1.25, -.40, .40, 1.25)


CONFIG = OrdinalV3Config()


def load_structure(folder):
    """The CSV reader selects only IDs/year: Q00–Q12 never enter the generator."""
    folder = Path(folder)
    tables = {name: pd.read_csv(folder / f"{name}.csv") for name in METADATA}
    tables["roster"] = pd.read_csv(folder / "synthetic_engagement.csv", usecols=IDENTIFIERS)[IDENTIFIERS]
    return tables


def generate(structure, config=CONFIG):
    roster = structure["roster"]
    if list(roster) != IDENTIFIERS:
        raise ValueError("Generation accepts roster identifiers only, never survey answers")
    assert config.factors == 3
    rng = np.random.default_rng(np.random.SeedSequence([config.seed, 10]))
    count = len(QUESTIONS)
    reliability = config.shared_variance_low + (config.shared_variance_high-config.shared_variance_low) * rng.beta(
        config.shared_variance_beta, config.shared_variance_beta, count)
    share = config.general_share_low + (config.general_share_high-config.general_share_low) * rng.beta(
        config.general_share_beta, config.general_share_beta, count)
    angle = rng.uniform(-config.contextual_angle_limit, config.contextual_angle_limit, count)
    contextual = np.sqrt(reliability * (1-share))
    global_loadings = np.column_stack([np.sqrt(reliability*share), contextual*np.cos(angle), contextual*np.sin(angle)])
    question_locations = rng.normal(0, config.question_location_sd, count)
    question_trends = rng.normal(0, config.question_trend_sd, count)
    item_scales = np.exp(rng.normal(0, config.item_scale_log_sd, count))
    survey = roster.copy(deep=True)
    for q in QUESTIONS:
        survey[q] = np.zeros(len(survey), dtype=np.int64)
    realized = []
    for ordinal, team_id in enumerate(structure["teams"].team_id):
        params = np.random.default_rng(np.random.SeedSequence([config.seed, 20, ordinal]))
        employee = np.random.default_rng(np.random.SeedSequence([config.seed, 30, ordinal]))
        annual = np.random.default_rng(np.random.SeedSequence([config.seed, 40, ordinal]))
        initial = roster[(roster.team_id == team_id) & (roster.survey_year == 2022)]
        ids = initial.respondent_id.tolist()
        n = len(ids)
        stable_factors = employee.normal(size=(n, config.factors))
        stable_items = employee.normal(size=(n, count))
        annual_factors = annual.normal(size=(n, config.factors))
        team_loadings = global_loadings + params.normal(0, config.team_loading_sd, (count, config.factors))
        team_scale = np.exp(params.normal(0, config.team_scale_log_sd))
        team_location = params.normal(0, config.team_location_sd)
        team_question_locations = params.normal(0, config.team_question_location_sd, count)
        team_trend = params.normal(0, config.team_trend_sd)
        loading_state = np.zeros_like(team_loadings)
        time_location = 0.
        for year in range(2022, 2027):
            index = roster.index[(roster.team_id == team_id) & (roster.survey_year == year)]
            assert roster.loc[index, "respondent_id"].tolist() == ids
            if year != 2022:
                annual_factors = config.annual_employee_ar*annual_factors + np.sqrt(1-config.annual_employee_ar**2)*annual.normal(size=(n, config.factors))
            factors = config.persistent_employee_weight*stable_factors + np.sqrt(1-config.persistent_employee_weight**2)*annual_factors
            loading_state = config.loading_ar*loading_state + annual.normal(0, config.annual_loading_sd, team_loadings.shape)
            loadings = team_loadings + loading_state
            # Bound latent shared variance, not observed Pearson coefficients.
            norm2 = np.square(loadings).sum(axis=1)
            loadings = loadings * np.minimum(1, np.sqrt(config.shared_variance_cap / norm2))[:, None]
            noise_loadings = np.sqrt(1-np.square(loadings).sum(axis=1))
            errors = config.persistent_item_weight*stable_items + np.sqrt(1-config.persistent_item_weight**2)*annual.normal(size=(n, count))
            time_location = config.team_time_ar*time_location + annual.normal(0, config.team_time_innovation_sd)
            location = (config.location + question_locations + team_location + team_question_locations
                        + (year-2022)*(config.annual_trend+team_trend+question_trends) + time_location
                        + annual.normal(0, config.question_time_innovation_sd, count))
            latent = location + team_scale*item_scales*(factors @ loadings.T + errors*noise_loadings)
            # Every one of the 65,000 ordinal scores is sampled anew. No ranks,
            # original categories, target correlations, or response edits are used.
            values = np.searchsorted(np.asarray(config.cutpoints), latent, side="right") + 1
            survey.loc[index, QUESTIONS] = values
            realized.append({"team_id":team_id, "year":year, "team_scale":float(team_scale),
                             "locations":location.tolist(), "loadings":loadings.tolist(),
                             "residual_loadings":noise_loadings.tolist()})
    tables = {name: structure[name].copy(deep=True) for name in METADATA}
    tables["synthetic_engagement"] = survey
    validation = validate(tables, "willowmere") | {"seed":config.seed}
    model = {"global_loadings":global_loadings.tolist(), "question_locations":question_locations.tolist(),
             "question_trends":question_trends.tolist(), "item_scales":item_scales.tolist(), "team_year_parameters":realized}
    return tables, model, validation


def export(folder, destination, config=CONFIG):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError("Existing candidate preserved; choose a new destination")
    structure = load_structure(folder)
    tables, realized, validation = generate(structure, config)
    output = destination / "outputs"
    output.mkdir(parents=True)
    for name in METADATA:
        (output / f"{name}.csv").write_bytes((Path(folder) / f"{name}.csv").read_bytes())
    tables["synthetic_engagement"].to_csv(output / "synthetic_engagement.csv", index=False)
    manifest = {"candidate":destination.name, "active":False, "config":asdict(config),
                "method":"fresh three-factor longitudinal Gaussian ordinal model with fixed cutpoints",
                "old_answers_used":False, "old_marginals_used":False, "benchmark_used_for_generation":False,
                "hierarchy_used_for_loadings":False, "seed_search":False, "model_adjustments":[],
                "newly_generated_response_cells":len(tables["synthetic_engagement"])*len(QUESTIONS),
                "rng_streams":{"global":10, "team_parameters":20, "persistent_employees":30, "annual":40},
                "roster_sha256":hashlib.sha256(structure["roster"].to_csv(index=False).encode()).hexdigest(),
                "sha256":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in output.iterdir()},
                "software":{"numpy":np.__version__, "pandas":pd.__version__}, "validation":validation}
    (destination / "METHODOLOGY.json").write_text(json.dumps(manifest, indent=2)+"\n")
    (destination / "REALIZED_MODEL.json").write_text(json.dumps(realized, indent=2)+"\n")
    return tables, manifest

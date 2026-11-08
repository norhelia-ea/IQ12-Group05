"""Approved two-factor fresh synthesis; no benchmark or detector dependencies.

Only roster identifiers and canonical metadata enter generation. Fixed seed and
configuration describe one candidate; reruns verify that same realization.
"""
from dataclasses import asdict, dataclass
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.polynomial.hermite import hermgauss
from numpy.polynomial.legendre import leggauss
from scipy.special import expit, logit

from iq12.config import QUESTIONS
from data_generation.generator import validate

IDENTIFIERS = ["organization_id", "respondent_id", "team_id", "survey_year"]
METADATA = ("organizations", "teams", "questions")


@dataclass(frozen=True)
class MinimalConfig:
    seed: int = 20261109
    concentration: float = 6.
    loading_low: float = .50
    loading_high: float = .98
    team_logit_sd: float = .10
    stable_factor: float = .82
    annual_factor: float = .38
    original_stable_item: float = .20
    original_annual_item: float = .48
    location: float = .35
    population_offset_sd: float = .16
    organization_offset_sd: float = .12
    team_offset_sd: float = .28
    annual_trend_mean: float = .015
    annual_trend_sd: float = .035
    annual_mean_sd: float = .10
    cutpoints: tuple = (-1.35, -.45, .35, 1.20)


CONFIG = MinimalConfig()
STREAMS = {"measurement":100, "team_parameters":200, "stable_employees":300,
           "annual_employees":400, "stable_item_residuals":500,
           "annual_item_residuals":600, "annual_means":700}


@lru_cache(maxsize=1)
def derive_parameters():
    """Original theoretical loading prior, integrated without survey inputs."""
    results=[]
    for order in (40,80):
        x,wx=leggauss(order);z,wz=hermgauss(order)
        primary=1+.2*x[:,None]
        secondary=.25*np.sqrt(2)*z[None,:]
        vf=CONFIG.stable_factor**2+CONFIG.annual_factor**2
        ve=CONFIG.original_stable_item**2+CONFIG.original_annual_item**2
        denom=np.sqrt(vf*(primary**2+secondary**2)+ve)
        a=np.sqrt(vf)*primary/denom;b=np.sqrt(vf)*secondary/denom
        weights=wx[:,None]/2*wz[None,:]/np.sqrt(np.pi)
        mu=float((weights*a).sum());second=float((weights*b*b).sum())
        results.append((mu,second,float((weights*a*a).sum()-mu*mu)))
    np.testing.assert_allclose(results[0],results[1],atol=1e-13,rtol=0)
    mu,bref,original_variance=results[1]
    low,high=CONFIG.loading_low,CONFIG.loading_high
    variance=(mu-low)*(high-mu)/(CONFIG.concentration+1)
    fraction=(mu-low)/(high-low)
    scale=np.sqrt(3*bref/(1-mu*mu-variance))
    assert 0<scale<1 and low<mu<high<1
    return {"mu":mu,"original_secondary_variance":bref,"original_primary_variance":original_variance,
            "primary_variance":variance,"beta_alpha":fraction*CONFIG.concentration,
            "beta_beta":(1-fraction)*CONFIG.concentration,"secondary_scale":float(scale),
            "factor_normalizer":float(np.sqrt(vf)),"stable_item_fraction":CONFIG.original_stable_item**2/ve,
            "factor_cross_year_correlation":CONFIG.stable_factor**2/vf,
            "expected_global_latent_pair_mean":mu*mu,
            "expected_global_latent_pair_sd":float(np.sqrt(2*mu*mu*variance+variance**2+bref**2)),
            "quadrature_orders":[40,80]}


def load_structure(folder):
    folder=Path(folder)
    result={k:pd.read_csv(folder/f"{k}.csv") for k in METADATA}
    roster=pd.read_csv(folder/'synthetic_engagement.csv',usecols=IDENTIFIERS)[IDENTIFIERS]
    result['roster']=roster.sort_values(['team_id','survey_year','respondent_id'],kind='stable').reset_index(drop=True)
    return result


def ordinal(values):
    """Upper-inclusive cutpoint convention required by the specification."""
    return np.searchsorted(np.asarray(CONFIG.cutpoints),values,side='left')+1


def generate(structure):
    if set(structure)!={*METADATA,'roster'} or list(structure['roster'])!=IDENTIFIERS:
        raise ValueError('Only metadata and roster identifiers are accepted, never response values')
    roster=structure['roster'].copy(deep=True)
    if roster.isna().any().any() or roster.duplicated(['respondent_id','survey_year']).any():
        raise ValueError('Invalid or duplicate roster')
    derived=derive_parameters()
    rng=np.random.default_rng(np.random.SeedSequence([CONFIG.seed,STREAMS['measurement']]))
    x=rng.beta(derived['beta_alpha'],derived['beta_beta'],13)
    if not np.all((x>0)&(x<1)):raise ValueError('Numerically invalid Beta draw; do not reroll')
    xi=rng.uniform(-1,1,13)
    population=rng.normal(0,CONFIG.population_offset_sd,13)
    organization=rng.normal(0,CONFIG.organization_offset_sd,13)
    survey=roster.copy(deep=True)
    survey[QUESTIONS]=0
    realized=[];latent_parts={k:[] for k in ['stable_factors','annual_factors','factors','stable_items','annual_items','item_residuals','latent_scores','respondent_ids']}
    canonical_teams=structure['teams'].sort_values('team_id').team_id.tolist()
    for index,team in enumerate(canonical_teams):
        stream=lambda purpose:np.random.default_rng(np.random.SeedSequence([CONFIG.seed,STREAMS[purpose],index]))
        params=stream('team_parameters');stable=stream('stable_employees')
        annual=stream('annual_employees');items=stream('stable_item_residuals')
        residual=stream('annual_item_residuals');means=stream('annual_means')
        first=roster[(roster.team_id==team)&(roster.survey_year==2022)]
        ids=first.respondent_id.tolist();n=len(ids)
        u=stable.normal(size=(n,2));r=items.normal(size=(n,13))
        perturb=params.normal(0,CONFIG.team_logit_sd,13)
        lam=CONFIG.loading_low+(CONFIG.loading_high-CONFIG.loading_low)*expit(logit(x)+perturb)
        beta=derived['secondary_scale']*np.sqrt(1-lam*lam)*xi
        psi=1-lam*lam-beta*beta
        if not np.all(psi>0):raise ValueError('Nonpositive residual variance; stop, never repair')
        covariance=np.outer(lam,lam)+np.outer(beta,beta)+np.diag(psi)
        np.testing.assert_allclose(np.diag(covariance),1,atol=1e-14)
        minimum=float(np.linalg.eigvalsh(covariance).min())
        if minimum<=0:raise ValueError('Covariance not positive definite')
        offset=params.normal(0,CONFIG.team_offset_sd,13)
        trend=params.normal(CONFIG.annual_trend_mean,CONFIG.annual_trend_sd,13)
        team_real={"team_id":team,"logit_perturbations":perturb.tolist(),"primary_loadings":lam.tolist(),
                   "secondary_loadings":beta.tolist(),"residual_variances":psi.tolist(),
                   "minimum_covariance_eigenvalue":minimum,"team_offsets":offset.tolist(),"trends":trend.tolist(),"annual_means":[]}
        v_all=[];f_all=[];eps_all=[];e_all=[];z_all=[]
        for year in range(2022,2027):
            rows=roster.index[(roster.team_id==team)&(roster.survey_year==year)]
            if roster.loc[rows,'respondent_id'].tolist()!=ids:raise ValueError('Roster changed across years')
            v=annual.normal(size=(n,2));eps=residual.normal(size=(n,13))
            factors=(CONFIG.stable_factor*u+CONFIG.annual_factor*v)/derived['factor_normalizer']
            chi=derived['stable_item_fraction'];noise=np.sqrt(chi)*r+np.sqrt(1-chi)*eps
            mean=CONFIG.location+population+organization+offset+(year-2022)*trend+means.normal(0,CONFIG.annual_mean_sd,13)
            latent=mean+factors[:,0,None]*lam+factors[:,1,None]*beta+noise*np.sqrt(psi)
            survey.loc[rows,QUESTIONS]=ordinal(latent)
            team_real['annual_means'].append(mean.tolist())
            v_all.append(v);f_all.append(factors);eps_all.append(eps);e_all.append(noise);z_all.append(latent)
        realized.append(team_real)
        for k,value in [('stable_factors',u),('stable_items',r),('respondent_ids',np.array(ids)),
                        ('annual_factors',np.stack(v_all)),('factors',np.stack(f_all)),('annual_items',np.stack(eps_all)),
                        ('item_residuals',np.stack(e_all)),('latent_scores',np.stack(z_all))]:latent_parts[k].append(value)
    tables={k:structure[k].copy(deep=True) for k in METADATA};tables['synthetic_engagement']=survey
    structural=validate(tables,'willowmere')
    realized_model={"derived":derived,"global_beta_draws":x.tolist(),"global_secondary_directions":xi.tolist(),
                    "global_primary_loadings":(CONFIG.loading_low+(CONFIG.loading_high-CONFIG.loading_low)*x).tolist(),
                    "population_offsets":population.tolist(),"organization_offsets":organization.tolist(),"teams":realized}
    arrays={k:np.concatenate(parts,axis=1 if k in {'annual_factors','factors','annual_items','item_residuals','latent_scores'} else 0) for k,parts in latent_parts.items()}
    return tables,realized_model,arrays,structural


def export(source,destination):
    destination=Path(destination);output=destination/'outputs'
    if output.exists() or (destination/'METHODOLOGY.json').exists():raise FileExistsError('Existing candidate preserved')
    tables,model,arrays,validation=generate(load_structure(source))
    # Nothing is exported until all mandatory structural checks have passed.
    output.mkdir(parents=True);(destination/'validation').mkdir(exist_ok=True)
    for name in METADATA:(output/f'{name}.csv').write_bytes((Path(source)/f'{name}.csv').read_bytes())
    tables['synthetic_engagement'].to_csv(output/'synthetic_engagement.csv',index=False)
    (destination/'REALIZED_MODEL.json').write_text(json.dumps(model,indent=2)+'\n')
    np.savez_compressed(destination/'validation/latent_processes.npz',**arrays)
    (destination/'validation/STRUCTURAL.json').write_text(json.dumps(validation,indent=2)+'\n')
    manifest={"candidate":destination.name,"active":False,"config":asdict(CONFIG),"derived":model['derived'],
              "rng_streams":STREAMS,"canonical_order":"team_id, survey_year, respondent_id; Q00-Q12",
              "old_answers_used":False,"benchmark_used_for_generation":False,"hierarchy_used":False,
              "seed_search":False,"parameter_adjustments":[],"new_response_cells":65000,
              "software":{"numpy":np.__version__,"pandas":pd.__version__},
              "csv_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.glob('*.csv')}}
    (destination/'METHODOLOGY.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return tables,model,arrays,validation

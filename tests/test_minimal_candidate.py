"""Approved single-seed candidate checks; no additional parameter/seed scenarios."""
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm,ttest_ind

from iq12 import analytics
from iq12.config import ROOT,QUESTIONS
from data_generation.minimal_model import CONFIG,derive_parameters,load_structure,generate,ordinal,IDENTIFIERS
from data_generation.candidate_analysis import CandidateRepository,scenario_engine
from scripts.audit_statistical_detection import validate_mapping

DEST=ROOT/'data_generation/willowmere/candidates/minimal_correlation_diversity'
SOURCE=ROOT/'data_generation/willowmere/outputs'


def test_approved_parameter_derivations():
    d=derive_parameters()
    assert CONFIG.seed==20261109 and CONFIG.concentration==6
    assert d['mu']==pytest.approx(.8448012464352603,abs=1e-14)
    assert d['secondary_scale']==pytest.approx(.6725149363389464,abs=1e-14)
    assert d['stable_item_fraction']==pytest.approx(.20**2/(.20**2+.48**2),abs=1e-15)
    assert d['factor_normalizer']**2==pytest.approx(.82**2+.38**2)
    assert d['primary_variance']==pytest.approx((d['mu']-.5)*(.98-d['mu'])/7)
    assert d['secondary_scale']**2/3*(1-d['mu']**2-d['primary_variance'])==pytest.approx(d['original_secondary_variance'])


def test_exact_upper_inclusive_ordinal_boundaries():
    cuts=np.array(CONFIG.cutpoints)
    np.testing.assert_array_equal(ordinal(cuts),[1,2,3,4])
    np.testing.assert_array_equal(ordinal(np.nextafter(cuts,np.inf)),[2,3,4,5])
    np.testing.assert_array_equal(ordinal([-1e10,1e10]),[1,5])


@pytest.fixture(scope='module')
def candidate():
    return CandidateRepository(DEST/'outputs')


def test_frozen_candidate_reproduces_and_is_isolated():
    tables,model,arrays,structural=generate(load_structure(SOURCE))
    for name,frame in tables.items():
        assert frame.to_csv(index=False).encode()==(DEST/'outputs'/f'{name}.csv').read_bytes()
    assert json.loads((DEST/'REALIZED_MODEL.json').read_text())==model
    with np.load(DEST/'validation/latent_processes.npz',allow_pickle=False) as saved:
        for key,value in arrays.items():np.testing.assert_array_equal(saved[key],value)
    for name in ['organizations','teams','questions']:
        assert (DEST/'outputs'/f'{name}.csv').read_bytes()==(SOURCE/f'{name}.csv').read_bytes()
    assert structural['employees']==1000 and structural['rows']==5000
    baseline=pd.read_csv(SOURCE/'synthetic_engagement.csv')
    pd.testing.assert_frame_equal(tables['synthetic_engagement'][IDENTIFIERS],baseline[IDENTIFIERS])
    assert not baseline.equals(tables['synthetic_engagement'])


def test_old_answers_cannot_influence_generation(tmp_path):
    for name in ['organizations','teams','questions']:(tmp_path/f'{name}.csv').write_bytes((SOURCE/f'{name}.csv').read_bytes())
    ids=pd.read_csv(SOURCE/'synthetic_engagement.csv',usecols=IDENTIFIERS)[IDENTIFIERS]
    outputs=[]
    for old_value in [1,5]:
        fixture=ids.copy();fixture[QUESTIONS]=old_value
        fixture.to_csv(tmp_path/'synthetic_engagement.csv',index=False)
        tables,_,_,_=generate(load_structure(tmp_path));outputs.append(tables['synthetic_engagement'])
    pd.testing.assert_frame_equal(*outputs)
    bad=load_structure(SOURCE);bad['roster']['Q00']=1
    with pytest.raises(ValueError,match='roster identifiers'):generate(bad)


def test_saved_covariance_and_longitudinal_equations():
    model=json.loads((DEST/'REALIZED_MODEL.json').read_text());d=model['derived']
    with np.load(DEST/'validation/latent_processes.npz',allow_pickle=False) as arr:
        expected=(.82*arr['stable_factors'][None,:,:]+.38*arr['annual_factors'])/d['factor_normalizer']
        np.testing.assert_allclose(expected,arr['factors'],atol=1e-14)
        expected=np.sqrt(d['stable_item_fraction'])*arr['stable_items'][None,:,:]+np.sqrt(1-d['stable_item_fraction'])*arr['annual_items']
        np.testing.assert_allclose(expected,arr['item_residuals'],atol=1e-14)
        start=0
        for team in model['teams']:
            n=int(np.char.startswith(arr['respondent_ids'],team['team_id']+'-').sum())
            lam=np.array(team['primary_loadings']);beta=np.array(team['secondary_loadings']);psi=np.array(team['residual_variances'])
            assert (psi>0).all()
            cov=np.outer(lam,lam)+np.outer(beta,beta)+np.diag(psi)
            np.testing.assert_allclose(cov.diagonal(),1,atol=1e-14)
            assert np.linalg.eigvalsh(cov).min()>0
            f=arr['factors'][:,start:start+n];e=arr['item_residuals'][:,start:start+n]
            z=np.array(team['annual_means'])[:,None,:]+f[:,:,0,None]*lam+f[:,:,1,None]*beta+e*np.sqrt(psi)
            np.testing.assert_allclose(z,arr['latent_scores'][:,start:start+n],atol=1e-14)
            start+=n
        assert start==1000


@pytest.mark.parametrize('threshold',[.70,.725,.75])
def test_all_contexts_use_real_unchanged_statistics_and_deduplication(candidate,threshold):
    engine=scenario_engine(threshold)
    for team in candidate.teams:
        for year in range(2022,2027):
            x=candidate.selected(team['team_id'],year);b=candidate.benchmark_year(year)
            result=engine.analyze(x,b,team['team_id'],year)
            welch=ttest_ind(x[QUESTIONS].to_numpy(float),b[QUESTIONS].to_numpy(float),axis=0,equal_var=False).pvalue
            np.testing.assert_allclose([result['scores'][q]['p_value'] for q in QUESTIONS],welch,atol=1e-14,rtol=1e-10)
            rt=x[QUESTIONS].corr().to_numpy();rb=b[QUESTIONS].corr().to_numpy()
            connected=set();unique=set()
            for a,c in combinations(range(13),2):
                z=(np.arctanh(rt[a,c])-np.arctanh(rb[a,c]))/np.sqrt(1/(len(x)-3)+1/(len(b)-3))
                if 2*norm.sf(abs(z))<=.05:unique.add((QUESTIONS[a],QUESTIONS[c]))
            for size in [2,3]:
                for ix in combinations(range(13),size):
                    if not all(welch[i]<=.05 for i in ix):continue
                    if not all(rt[a,c]>threshold for a,c in combinations(ix,2)):continue
                    gaps=[result['scores'][QUESTIONS[i]]['gap'] for i in ix]
                    if all(g>0 for g in gaps):connected.add(('Connected Strength',tuple(QUESTIONS[i] for i in ix)))
                    if all(g<0 for g in gaps):connected.add(('Connected Weakness',tuple(QUESTIONS[i] for i in ix)))
            inv=result['inventory'];validate_mapping(inv)
            assert {(i['type'],tuple(i['questions'])) for i in inv if i['type'].startswith('Connected')}==connected
            assert {tuple(i['questions']) for i in inv if i['type']=='Unique Relationship'}==unique
    assert analytics.QUALIFICATION_POLICY.connected_r_min_exclusive==.75 and analytics.ALPHA==.05


def test_candidate_repository_preserves_q00_exclusion(candidate):
    for year in range(2022,2027):
        summary=candidate.score_summary('all',year)
        assert summary['overall']==pytest.approx(candidate.selected('all',year)[QUESTIONS[1:]].mean(axis=1).mean())
    from iq12.data import DataRepository
    assert DataRepository().survey.equals(pd.read_csv(SOURCE/'synthetic_engagement.csv'))

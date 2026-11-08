"""Actual fresh V3 responses, not mocked outputs or detection-target fixtures."""
from itertools import combinations
import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from scipy.stats import ttest_ind

from iq12 import analytics
from iq12.config import ROOT, QUESTIONS
from iq12.data import DataRepository
from iq12.storage import Store
from data_generation.ordinal_v3 import load_structure, generate, export, CONFIG, IDENTIFIERS
from data_generation.varied_correlations import load_tables
from data_generation.candidate_analysis import CandidateRepository, scenario_engine, descriptive_tables
from data_generation.v3_analysis import trio_overlap, concentration, engagement_realism

SOURCE = ROOT / 'data_generation/willowmere/outputs'


@pytest.fixture(scope='module')
def fresh(tmp_path_factory):
    destination = tmp_path_factory.mktemp('v3')/'fresh'
    tables, manifest = export(SOURCE, destination)
    return destination, tables, manifest


def test_fresh_generation_preserves_structure_not_old_answers_and_reproduces(fresh):
    destination, tables, manifest = fresh
    structure = load_structure(SOURCE)
    assert list(structure['roster']) == IDENTIFIERS
    repeated, model, validation = generate(structure)
    for key, frame in repeated.items():
        pd.testing.assert_frame_equal(frame, tables[key])
        assert frame.to_csv(index=False).encode() == (destination/'outputs'/f'{key}.csv').read_bytes()
    assert manifest['old_answers_used'] is False and manifest['old_marginals_used'] is False
    assert manifest['newly_generated_response_cells'] == 65000 and manifest['config']['seed'] == 20261107
    for key in ('organizations','teams','questions'):
        assert (destination/'outputs'/f'{key}.csv').read_bytes() == (SOURCE/f'{key}.csv').read_bytes()
    old = pd.read_csv(SOURCE/'synthetic_engagement.csv')
    new = tables['synthetic_engagement']
    pd.testing.assert_frame_equal(old[IDENTIFIERS], new[IDENTIFIERS])
    assert len(new) == 5000 and new.respondent_id.nunique() == 1000
    assert new.groupby('respondent_id').size().eq(5).all()
    assert new.groupby('respondent_id').team_id.nunique().eq(1).all()
    assert new[QUESTIONS].isin(range(1,6)).all().all() and not new.isna().any().any()
    assert all(pd.api.types.is_integer_dtype(new[q]) for q in QUESTIONS)
    assert not np.array_equal(old[QUESTIONS].mean().to_numpy(), new[QUESTIONS].mean().to_numpy())
    with pytest.raises(FileExistsError): export(SOURCE,destination)


def test_no_dependence_on_previous_response_values(tmp_path):
    for key in ('organizations','teams','questions'):
        (tmp_path/f'{key}.csv').write_bytes((SOURCE/f'{key}.csv').read_bytes())
    old = pd.read_csv(SOURCE/'synthetic_engagement.csv')
    results=[]
    for replacement in (1,5):
        supplied = old.copy()
        supplied[QUESTIONS] = replacement
        supplied.to_csv(tmp_path/'synthetic_engagement.csv',index=False)
        output,_,_ = generate(load_structure(tmp_path))
        results.append(output['synthetic_engagement'])
    pd.testing.assert_frame_equal(*results)
    bad=load_structure(tmp_path)
    bad['roster']['Q00']=1
    with pytest.raises(ValueError,match='roster identifiers only'): generate(bad)


def test_latent_covariances_are_valid_and_general_factor_not_always_dominant(fresh):
    destination, tables, manifest = fresh
    realized=json.loads((destination/'REALIZED_MODEL.json').read_text())
    global_loadings=np.asarray(realized['global_loadings'])
    shares=global_loadings[:,0]**2/np.square(global_loadings).sum(axis=1)
    assert shares.min()<.5<shares.max()
    for item in realized['team_year_parameters']:
        w=np.asarray(item['loadings']);noise=np.asarray(item['residual_loadings'])
        covariance=w@w.T+np.diag(noise**2)
        assert np.allclose(np.diag(covariance),1)
        assert np.linalg.eigvalsh(covariance).min()>.059999
        assert np.all(noise>0)


@pytest.mark.parametrize('threshold',[.7,.725,.75])
def test_all_55_fresh_contexts_match_unchanged_connected_welch_and_display_rules(fresh,threshold):
    destination,tables,_=fresh
    benchmark=load_tables(ROOT/'data_generation/benchmark/outputs')['synthetic_engagement']
    engine=scenario_engine(threshold)
    for team in tables['teams'].team_id:
        for year in range(2022,2027):
            x=tables['synthetic_engagement'].query('team_id==@team and survey_year==@year')
            b=benchmark[benchmark.survey_year==year]
            result=engine.analyze(x,b,team,year)
            reference=ttest_ind(x[QUESTIONS].to_numpy(float),b[QUESTIONS].to_numpy(float),axis=0,equal_var=False).pvalue
            assert np.allclose([result['scores'][q]['p_value'] for q in QUESTIONS],reference,rtol=1e-10,atol=1e-14)
            r=x[QUESTIONS].corr().to_numpy();expected=set()
            for size in (2,3):
                for indices in combinations(range(13),size):
                    scores=[result['scores'][QUESTIONS[i]] for i in indices]
                    if not all(s['p_value']<=.05 for s in scores):continue
                    if not all(r[a,b]>threshold for a,b in combinations(indices,2)):continue
                    for label,sign in [('Connected Strength',1),('Connected Weakness',-1)]:
                        if all(sign*s['gap']>0 for s in scores):expected.add((label,tuple(QUESTIONS[i] for i in indices)))
            items=result['inventory'];by_id={i['id']:i for i in items}
            assert {(i['type'],tuple(i['questions'])) for i in items if i['type'].startswith('Connected')}==expected
            assert len(by_id)==len(items)
            for item in items:
                if item['type']=='Score Difference':assert item['displayed']
                if item['displayed'] and item['type']!='Score Difference':assert item['progress_id']==item['id']
                if item['suppression_reason']=='contained_connected_pair':
                    assert all(by_id[parent]['type']==item['type'] and len(by_id[parent]['questions'])==3 and set(item['questions'])<=set(by_id[parent]['questions']) for parent in item['represented_by_ids'])
    assert analytics.QUALIFICATION_POLICY.connected_r_min_exclusive==.75 and analytics.ALPHA==.05


def test_q00_excluded_from_fresh_engagement_scores_and_persistence_valid(fresh):
    _,tables,_=fresh
    _,levels=descriptive_tables('V3',tables)
    changed={k:v.copy() for k,v in tables.items()};changed['synthetic_engagement']['Q00']=5
    _,other=descriptive_tables('V3',changed)
    pd.testing.assert_frame_equal(levels,other)
    scores,persistence,quality=engagement_realism('V3',tables)
    assert np.allclose(scores.engagement_score_q01_q12,tables['synthetic_engagement'][QUESTIONS[1:]].mean(axis=1))
    assert len(scores)==5000 and quality['response_cells']==65000
    assert sum(quality['response_category_counts'].values())==65000
    assert persistence.employee_pairs.gt(0).all()
    assert persistence.composite_pearson_r.between(-1,1).all()


def test_actual_app_routes_load_v3_only_in_private_repository(fresh,tmp_path,monkeypatch):
    import iq12.main as main
    destination,tables,_=fresh
    repo=CandidateRepository(destination/'outputs');isolated=Store(tmp_path/'v3.sqlite3')
    monkeypatch.setattr(main,'repository',lambda:repo)
    monkeypatch.setattr(main,'store',lambda:isolated)
    def forbidden(*args,**kwargs):pytest.fail('No Azure requests permitted for statistical validation')
    monkeypatch.setattr('iq12.ai.client.azure_client',forbidden)
    monkeypatch.setattr('iq12.ai.rag.azure_client',forbidden)
    with TestClient(main.app) as client:
        assert client.post('/api/session',json={'profile':'coordinator'}).status_code==200
        for year in range(2022,2027):
            for team in repo.teams:
                response=client.get('/api/analysis',params={'team_id':team['team_id'],'year':year})
                assert response.status_code==200
                assert response.json()['team_id']==team['team_id']
            summary=client.get('/api/scores',params={'team_id':'all','year':year}).json()
            assert summary['respondents']==1000
            assert summary['overall']==pytest.approx(repo.selected('all',year)[QUESTIONS[1:]].mean(axis=1).mean())
    active=DataRepository()
    assert active.survey.equals(pd.read_csv(SOURCE/'synthetic_engagement.csv'))
    assert not active.survey.equals(tables['synthetic_engagement'])

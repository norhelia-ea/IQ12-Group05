import math
import numpy as np
import pandas as pd
import pytest
from scipy.stats import ttest_ind, norm
from iq12.analytics import welch_from_summary, fisher, connected_qualifies, percentile, map_issues, analyze, choose_tier
from iq12.config import QUESTIONS

def test_welch_matches_independent_reference():
    a=np.array([1,2,3,3,4,5]);b=np.array([2,3,4,4,5,5,5,3,4])
    got=welch_from_summary(a.mean(),a.var(ddof=1),len(a),b.mean(),b.var(ddof=1),len(b))
    reference=ttest_ind(a,b,equal_var=False)
    assert got['t_statistic']==pytest.approx(reference.statistic)
    assert got['p_value']==pytest.approx(reference.pvalue)
    assert got['df']==pytest.approx(reference.df)

def test_fisher_uses_independent_correlation_standard_error():
    result=fisher(.7,.3,100,500)
    se=math.sqrt(1/97+1/497)
    z=(math.atanh(.7)-math.atanh(.3))/se
    assert result['standard_error']==pytest.approx(se)
    assert result['z']==pytest.approx(z)
    assert result['p_value']==pytest.approx(2*norm.sf(abs(z)))

@pytest.mark.parametrize('rt,nt',[(1,100),(-1,100),(float('nan'),100),(.8,3)])
def test_fisher_undefined_results_are_explicit(rt,nt):
    assert fisher(rt,.5,nt,100)['p_value'] is None

def test_connected_requires_strict_positive_edges_and_every_score_direction():
    assert connected_qualifies([.1,.2,.3],[.71,.8,.9],True)
    assert not connected_qualifies([.1,.2],[.70],True)
    assert not connected_qualifies([.1,.2],[-.9],True)
    assert not connected_qualifies([.1,0],[.9],True)
    assert not connected_qualifies([-.1,.2],[.9],False)
    assert not connected_qualifies([-.1,-.2,-.3],[.8,.9,.69],False)
    assert connected_qualifies([-.01,-.02],[.8],False)

def fixture_item(kind,qs,id,edges=None):
    return {'type':kind,'questions':qs,'id':id,'edges':edges or []}

def test_duplicate_representations_share_issue_without_deleting_inventory():
    trio=fixture_item('Connected Strength',['Q01','Q02','Q03'],'trio')
    pair=fixture_item('Connected Strength',['Q01','Q02'],'pair')
    unique=fixture_item('Unique Relationship',['Q01','Q02'],'unique',[{'team_r':.8,'benchmark_r':.4}])
    score=fixture_item('Score Difference',['Q01'],'score')
    items=map_issues([trio,pair,unique,score])
    assert len(items)==4
    assert {i['issue_id'] for i in items}=={'trio'}

def test_overlapping_trios_remain_separate_and_reversed_relationship_is_distinct():
    items=map_issues([fixture_item('Connected Strength',['Q01','Q02','Q03'],'a'),fixture_item('Connected Strength',['Q01','Q02','Q04'],'b'),fixture_item('Unique Relationship',['Q01','Q02'],'reversal',[{'team_r':.8,'benchmark_r':-.4}])])
    assert {i['issue_id'] for i in items}=={'a','b','reversal'}

def test_percentile_midrank_and_equal_unit_weighting():
    assert percentile(3,[1,2,3,4,5])==50
    assert percentile(1,[1]*20)==50
    assert percentile(0,[1,2,3])==0

def test_real_pipeline_retains_connected_candidates_without_score_test_gate():
    # Test fixture deliberately has known relationships; never demo data.
    rng=np.random.default_rng(12)
    x=rng.integers(1,6,200)
    team=pd.DataFrame({q:x.copy() for q in QUESTIONS})
    bench=pd.DataFrame({q:np.clip(x+.001,1,5) for q in QUESTIONS})
    result=analyze(team,bench,'fixture',2026)
    connected=[i for i in result['inventory'] if i['type']=='Connected Weakness']
    assert connected
    assert all(len(i['questions']) in [2,3] for i in connected)
    assert any(s['p_value']>.20 for i in connected for s in i['scores'].values())
    assert all(i['type']!='Unique Relationship' for i in result['inventory']) # perfect correlations not silently clipped

def test_adaptive_ladder_does_not_change_thresholds_or_drop_excess_findings():
    items=[]
    for q in QUESTIONS:
        for k,p in enumerate([.01,.07,.19]):
            items.append({'type':'Score Difference','questions':[q],'p_value':p,'id':q+str(k)})
    alpha,reports,shortfall=choose_tier(items)
    assert alpha==.10 and not shortfall
    assert [r['alpha'] for r in reports]==[.05,.10,.15,.20]

def test_unreachable_zero_coverage_does_not_force_relaxation():
    items=[{'type':'Score Difference','questions':[q],'p_value':.01,'id':q+str(k)} for q in QUESTIONS[1:] for k in range(2)]
    alpha,reports,shortfall=choose_tier(items)
    assert alpha==.05 and shortfall
    assert all(r['counts']['Q00']==0 for r in reports)

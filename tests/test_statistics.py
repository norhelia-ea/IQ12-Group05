import math
import numpy as np
import pandas as pd
import pytest
from scipy.stats import ttest_ind, norm
from iq12.analytics import welch_from_summary, fisher, connected_qualifies, percentile, map_issues, analyze, choose_tier, qualifies, coverage_by_type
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
    assert connected_qualifies([.1,.2,.3],[.76,.8,.9],True,[.01,.02,.05])
    assert not connected_qualifies([.1,.2],[.75],True,[.01,.02])
    assert connected_qualifies([.1,.2],[np.nextafter(.75, 1)],True,[.01,.02])
    assert not connected_qualifies([.1,.2],[-.9],True,[.01,.02])
    assert not connected_qualifies([.1,0],[.9],True,[.01,.02])
    assert not connected_qualifies([-.1,.2],[.9],False,[.01,.02])
    assert not connected_qualifies([-.1,-.2,-.3],[.8,.9,.75],False,[.01,.02,.03])
    assert connected_qualifies([-.01,-.02],[.8],False,[.01,.02])


@pytest.mark.parametrize('bad', [.05000001, .10, .20, None, float('nan'), -0.01])
@pytest.mark.parametrize('positive', [True, False])
def test_every_connected_item_must_pass_welch(bad, positive):
    gaps = [.1,.2,.3] if positive else [-.1,-.2,-.3]
    for index in range(3):
        p_values = [.01,.02,.05]
        p_values[index] = bad
        assert not connected_qualifies(gaps,[.8,.9,.85],positive,p_values)


@pytest.mark.parametrize('kind', ['Score Difference', 'Unique Relationship'])
def test_score_and_fisher_qualification_are_fixed_and_inclusive(kind):
    assert qualifies({'type':kind,'p_value':.05})
    assert qualifies({'type':kind,'p_value':0.0})
    for p in [np.nextafter(.05, 1), .10, .15, .20, None, float('nan')]:
        assert not qualifies({'type':kind,'p_value':p})

def fixture_item(kind,qs,id=None,edges=None):
    from iq12.contracts import detection_id
    return {'type':kind,'questions':qs,'id':detection_id('fixture',2026,kind,qs),'edges':edges or []}

def test_contained_findings_preserved_without_inheriting_progress():
    trio=fixture_item('Connected Strength',['Q01','Q02','Q03'])
    pair=fixture_item('Connected Strength',['Q01','Q02'])
    unique=fixture_item('Unique Relationship',['Q01','Q02'],edges=[{'team_r':.8,'benchmark_r':-.4}])
    score=fixture_item('Score Difference',['Q01'])
    items={i['id']:i for i in map_issues([trio,pair,unique,score])}
    assert len(items)==4
    assert items[trio['id']]['progress_id']==trio['id']
    for item in [pair,unique]:
        assert not items[item['id']]['displayed']
        assert items[item['id']]['represented_by_ids']==(trio['id'],)
        assert items[item['id']]['progress_id'] is None
    assert items[score['id']]['displayed']
    assert items[score['id']]['progress_id'] is None
    assert items[score['id']]['covered_by_displayed_relationship_ids']==(trio['id'],)


def test_overlapping_trios_have_no_arbitrary_parent_and_single_overlap_unique_remains():
    a=fixture_item('Connected Weakness',['Q01','Q04','Q06'])
    b=fixture_item('Connected Weakness',['Q01','Q04','Q08'])
    pair=fixture_item('Connected Weakness',['Q01','Q04'])
    unique=fixture_item('Unique Relationship',['Q01','Q09'])
    score=fixture_item('Score Difference',['Q01'])
    standalone=fixture_item('Score Difference',['Q12'])
    original=[a,b,pair,unique,score,standalone]
    items={i['id']:i for i in map_issues(original)}
    assert items=={i['id']:i for i in map_issues(list(reversed(original)))}
    assert set(items[pair['id']]['represented_by_ids'])=={a['id'],b['id']}
    assert set(items[score['id']]['covered_by_displayed_relationship_ids'])=={a['id'],b['id'],unique['id']}
    assert {i['progress_id'] for i in items.values() if i['counts_toward_progress']}=={a['id'],b['id'],unique['id'],standalone['id']}
    assert all('displayed' not in item for item in original)  # resolver does not mutate input

def test_percentile_midrank_and_equal_unit_weighting():
    assert percentile(3,[1,2,3,4,5])==50
    assert percentile(1,[1]*20)==50
    assert percentile(0,[1,2,3])==0

def test_pipeline_rejects_connected_patterns_without_welch_qualification():
    # Test fixture deliberately has known relationships; never demo data.
    rng=np.random.default_rng(12)
    x=rng.integers(1,6,200)
    team=pd.DataFrame({q:x.copy() for q in QUESTIONS})
    bench=pd.DataFrame({q:np.clip(x+.001,1,5) for q in QUESTIONS})
    result=analyze(team,bench,'fixture',2026)
    connected=[i for i in result['inventory'] if i['type']=='Connected Weakness']
    assert not connected
    assert all(i['type']!='Unique Relationship' for i in result['inventory']) # perfect correlations not silently clipped

def test_fixed_policy_does_not_relax_for_coverage():
    items=[]
    for q in QUESTIONS:
        for k,p in enumerate([.01,.07,.19]):
            items.append({'type':'Score Difference','questions':[q],'p_value':p,'id':q+str(k)})
    alpha,reports,shortfall=choose_tier(items)
    assert alpha==.05 and shortfall is None
    assert [r['alpha'] for r in reports]==[.05]
    assert set(reports[0]['counts'].values()) == {1}

def test_zero_coverage_is_reported_without_inventing_a_target():
    items=[{'type':'Score Difference','questions':[q],'p_value':.01,'id':q+str(k)} for q in QUESTIONS[1:] for k in range(2)]
    alpha,reports,shortfall=choose_tier(items)
    assert alpha==.05 and shortfall is None
    assert all(r['counts']['Q00']==0 for r in reports)


@pytest.mark.parametrize('positive', [False, True])
def test_connected_pipeline_keeps_all_qualifying_pairs_and_trios_with_evidence(positive):
    # Known-outcome fixture, never independently generated demo data.
    x = np.tile(np.arange(1,6), 60)
    team = pd.DataFrame({q:x.copy() for q in QUESTIONS})
    bench = pd.DataFrame({q:np.clip(x+1,1,5) for q in QUESTIONS})
    if positive:
        team, bench = bench, team
    result = analyze(team,bench,'fixture',2026)
    kind = 'Connected Strength' if positive else 'Connected Weakness'
    pairs = [i for i in result['inventory'] if i['type']==kind and len(i['questions'])==2]
    trios = [i for i in result['inventory'] if i['type']==kind and len(i['questions'])==3]
    assert len(pairs)==math.comb(13,2) and len(trios)==math.comb(13,3)
    assert result['alpha']==.05 and result['coverage_shortfall'] is None
    for item in pairs + trios:
        assert all((s['gap']>0 if positive else s['gap']<0) and s['p_value']<=.05 and s['evidence_tier']==.05 for s in item['scores'].values())
        assert all(e['team_r']>.75 for e in item['edges'])
        assert item['evidence_tier']==item['first_qualifying_tier']==.05
    assert result['coverage_by_type']==coverage_by_type(result['inventory'])
    assert all(sum(types.values())==result['coverage'][q] for q,types in result['coverage_by_type'].items())


@pytest.mark.parametrize('index', [0,1,2])
def test_each_trio_edge_must_strictly_exceed_threshold(index):
    edges = [.8,.85,.9]
    edges[index] = .75
    assert not connected_qualifies([.1,.2,.3], edges, True, [.01,.02,.03])

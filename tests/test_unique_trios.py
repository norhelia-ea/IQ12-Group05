"""Approved Unique trio extension; synthetic fixtures only, no live GWU/state."""
from copy import deepcopy
from itertools import combinations
from types import SimpleNamespace
from uuid import uuid4
import numpy as np
import pytest
from scipy.stats import false_discovery_control
from iq12 import analytics
from iq12.config import QUESTIONS, ROOT
from iq12.contracts import LocalV2QualificationPolicy, DetectionIdentity, detection_id
from test_api import client, login


@pytest.fixture
def bh(monkeypatch):
    monkeypatch.setattr(analytics,'QUALIFICATION_POLICY',LocalV2QualificationPolicy())


def pair(a,b,difference=.2,p=.01):
    qs=sorted([a,b])
    return dict(id=detection_id('WH-O01-T01',2026,'Unique Relationship',qs),
        type='Unique Relationship',questions=qs,team_id='WH-O01-T01',year=2026,p_value=p,bh_adjusted_p_value=p,
        scores={q:{'gap':-.2} for q in qs},edges=[dict(a=qs[0],b=qs[1],team_r=.4+difference,
        benchmark_r=.4,difference=difference,p_value=p,bh_adjusted_p_value=p)])


def trio_fixture(differences=(.2,.3,.1),ps=(.01,.02,.05)):
    return [pair(a,b,d,p) for (a,b),d,p in zip(combinations(QUESTIONS[:3],2),differences,ps)]


@pytest.mark.parametrize('differences',[(.2,.3,.1),(-.2,-.3,-.1)])
def test_all_three_significant_same_direction_and_no_minimum_r(bh,differences):
    items=trio_fixture(differences)
    before=deepcopy(items)
    analytics.add_unique_trios(items)
    assert items[:3]==before and len(items)==4
    trio=items[-1]
    assert trio['p_value'] is None  # No invented joint Fisher p-value.
    assert len(trio['edges'])==3 and analytics.qualifies(trio)
    assert trio['relationship_direction']==('higher' if differences[0]>0 else 'lower')
    assert DetectionIdentity.parse(trio['id']).questions==tuple(QUESTIONS[:3])
    analytics.add_unique_trios(items)
    assert len(items)==4


@pytest.mark.parametrize('ds,ps',[
 ((.2,-.2,.2),(.01,.01,.01)),((.2,0,.2),(.01,.01,.01)),
 ((.2,.2,.2),(.01,.01,.0500001)),((.2,.2,.2),(.01,.01,None))])
def test_mixed_zero_direction_or_failing_pair_cannot_form_trio(bh,ds,ps):
    items=trio_fixture(ds,ps)
    analytics.add_unique_trios(items)
    assert len(items)==3


def test_bh_family_stays_78_with_no_prefilter_and_no_recorrection_of_trios(bh):
    items=[pair(a,b,p=.0001 if a in QUESTIONS[:3] and b in QUESTIONS[:3] else .8)
           for a,b in combinations(QUESTIONS,2)]
    raw=[i['p_value'] for i in items]
    expected=false_discovery_control(raw,method='bh')
    analytics.prepare_fisher_evidence(items)
    assert [i['bh_adjusted_p_value'] for i in items]==pytest.approx(expected)
    analytics.add_unique_trios(items)
    assert len(items)==79 and items[-1]['bh_family_size']==78
    analytics.prepare_fisher_evidence(items)
    assert [i['bh_adjusted_p_value'] for i in items[:78]]==pytest.approx(expected)
    assert [i['p_value'] for i in items[:78]]==raw
    assert [e['bh_adjusted_p_value'] for e in items[-1]['edges']]==pytest.approx(expected[[0,1,12]])


def test_contained_pairs_hidden_but_all_overlapping_trios_independent(bh):
    items=[pair(a,b) for a,b in combinations(QUESTIONS[:4],2)]
    analytics.add_unique_trios(items)
    mapped=analytics.map_issues(items)
    trios=[i for i in mapped if len(i['questions'])==3]
    assert len(trios)==4 and all(i['displayed'] and i['progress_id']==i['id'] for i in trios)
    pairs=[i for i in mapped if len(i['questions'])==2]
    assert all(not i['displayed'] and i['suppression_reason']=='contained_unique_pair' and not i['counts_toward_progress'] for i in pairs)
    assert all(len(i['represented_by_ids'])==2 for i in pairs)


@pytest.mark.parametrize('kind',['Connected Strength','Connected Weakness'])
def test_connected_pair_breaks_unique_trio_and_retains_uncovered_unique_pairs(bh,kind):
    items=trio_fixture()
    analytics.add_unique_trios(items)
    c={**deepcopy(items[0]),'type':kind,'id':detection_id('WH-O01-T01',2026,kind,['Q00','Q01'])}
    mapped=analytics.map_issues(items+[c]);shown=[i for i in mapped if i['displayed']]
    assert {(i['type'],tuple(i['questions'])) for i in shown}=={
        (kind,('Q00','Q01')),('Unique Relationship',('Q00','Q02')),('Unique Relationship',('Q01','Q02'))}
    assert next(i for i in mapped if len(i['questions'])==3)['suppression_reason']=='connected_precedence'
    assert len({i['progress_id'] for i in shown})==3


def test_connected_shared_one_question_does_not_hide_unique_trio(bh):
    items=trio_fixture();analytics.add_unique_trios(items)
    c={**pair('Q00','Q04'),'type':'Connected Weakness','id':detection_id('WH-O01-T01',2026,'Connected Weakness',['Q00','Q04'])}
    mapped=analytics.map_issues(items+[c])
    assert next(i for i in mapped if len(i['questions'])==3)['displayed']


def test_connected_trio_precedence_keeps_uncovered_unique_pairs_and_score_evidence(bh):
    items=trio_fixture();analytics.add_unique_trios(items)
    c=dict(id=detection_id('WH-O01-T01',2026,'Connected Weakness',['Q00','Q01','Q05']),
           type='Connected Weakness',questions=['Q00','Q01','Q05'],team_id='WH-O01-T01',year=2026,edges=[],scores={})
    score=dict(id=detection_id('WH-O01-T01',2026,'Score Difference',['Q02']),type='Score Difference',
               questions=['Q02'],team_id='WH-O01-T01',year=2026,edges=[],scores={},p_value=.01)
    mapped=analytics.map_issues(items+[c,score]);by_id={i['id']:i for i in mapped}
    trio=by_id[items[-1]['id']]
    assert not trio['displayed'] and trio['represented_by_ids']==(c['id'],)
    assert by_id[items[1]['id']]['displayed'] and by_id[items[2]['id']]['displayed']
    assert by_id[score['id']]['displayed'] and not by_id[score['id']]['counts_toward_progress']


@pytest.fixture
def v2_repo(bh,monkeypatch):
    import iq12.data as data
    monkeypatch.setattr(data,'WILLOWMERE_DIR',ROOT/'data_generation/willowmere/candidates/varied_correlations_v2/outputs')
    return data.DataRepository()


def test_real_pair_history_stays_read_only_and_new_trio_starts_pending(client,v2_repo,monkeypatch):
    import iq12.main as main
    monkeypatch.setattr(main,'repository',lambda:v2_repo)
    login(client)
    team='WH-O01-T01';year=2026
    inv=v2_repo.analysis(team,year)['inventory']
    trio=next(i for i in inv if i['type']=='Unique Relationship' and len(i['questions'])==3 and i['displayed'])
    hidden=next(i for i in inv if trio['id'] in i['represented_by_ids'])
    store=main.store();pair_id=hidden['id'];scope={'team_id':team,'year':year,'finding_id':trio['id']}
    store.update_detection(pair_id,team,year,'coordinator',addressed=True,feedback='Preserved pair feedback.')
    store.append_note(team,year,pair_id,str(uuid4()),'Original pair note.','coordinator')
    store.save_messages(team,year,pair_id,'Original user message.','Original assistant reply.')
    payload={'snapshot_id':str(uuid4()),'what_it_means':'Original pair AI explanation.', 'questions':['A?','B?','C?'],'citations':[]}
    store.save_snapshot_generation('historical-pair-key',hidden,payload,(), 'iq12-local-v2-bh05-r070-1','old-prompt','old-corpus')
    with store.db() as db:before=list(db.iterdump())
    monkeypatch.setattr('iq12.ai.client.azure_client',lambda:pytest.fail('No live calls for pair history'))
    history=client.get('/api/notes/contained-pairs',params=scope)
    assert history.status_code==200
    record=next(i for i in history.json()['pairs'] if i['id']==pair_id)
    assert record['state']['addressed']==1 and record['notes'][0]['text']=='Original pair note.'
    assert len(record['messages'])==2 and record['snapshots'][0]['snapshot_id']==payload['snapshot_id']
    restored=client.get('/api/ai/snapshots/'+payload['snapshot_id'],params={**scope,'finding_id':pair_id})
    assert restored.json()['details']==payload
    with store.db() as db:assert list(db.iterdump())==before
    assert trio['id'] not in store.detection_states(team,year)
    progress=main.progress_payload(v2_repo.analysis(team,year),store.detection_states(team,year))
    assert progress['done']==0
    assert client.post('/api/status',params={**scope,'finding_id':pair_id},json={'addressed':True}).status_code==409
    assert client.post('/api/status',params=scope,json={'addressed':True}).status_code==200
    assert store.detection_states(team,year)[pair_id]['addressed']==1
    states=store.detection_states(team,year)
    assert main.progress_payload(v2_repo.analysis(team,year),states)['done']==1
    assert all(i['id'] not in states for i in inv if i['displayed'] and i['type']=='Unique Relationship' and i['id']!=trio['id'])
    assert store.notes(team,year,trio['id'])==[] and store.snapshot(team,year,trio['id']) is None
    # Access is enforced before historical records can be returned.
    assert client.post('/api/access/WH-O01-T02',json={'enabled':True}).status_code==200
    assert login(client,'WH-O01-T02').status_code==200
    assert client.get('/api/notes/contained-pairs',params=scope).status_code in {401,403}


def test_all_55_contexts_match_independent_pairwise_trio_and_display_oracle(v2_repo):
    """Reconstruct all 4,290 Fisher comparisons without the grouping helper."""
    from scipy.stats import norm
    import pandas as pd
    totals={'raw':0,'displayed':0,'pairs':0,'progress':0}
    baseline=pd.read_csv(ROOT/'tests/fixtures/validated_v2_context_counts.csv')
    for team in v2_repo.teams:
        tid=team['team_id']
        for year in range(2022,2027):
            inventory=v2_repo.analysis(tid,year)['inventory']
            x=v2_repo.selected(tid,year)[QUESTIONS].to_numpy(dtype=float)
            b=v2_repo.benchmark_year(year)[QUESTIONS].to_numpy(dtype=float)
            rt,rb=np.corrcoef(x,rowvar=False),np.corrcoef(b,rowvar=False)
            indices=list(combinations(range(13),2))
            se=np.sqrt(1/(len(x)-3)+1/(len(b)-3))
            pvalues=[2*norm.sf(abs((np.arctanh(rt[a,c])-np.arctanh(rb[a,c]))/se)) for a,c in indices]
            adjusted=false_discovery_control(pvalues,method='bh')
            qualified={tuple(QUESTIONS[j] for j in edge):rt[edge]-rb[edge] for edge,p in zip(indices,adjusted) if p<=.05}
            expected=set()
            for qs in combinations(QUESTIONS,3):
                edges=list(combinations(qs,2))
                if all(e in qualified for e in edges):
                    ds=[qualified[e] for e in edges]
                    if all(d>0 for d in ds) or all(d<0 for d in ds):expected.add(qs)
            trios=[i for i in inventory if i['type']=='Unique Relationship' and len(i['questions'])==3]
            assert {tuple(i['questions']) for i in trios}==expected
            connected=[set(i['questions']) for i in inventory if i['type'].startswith('Connected')]
            visible={qs for qs in expected if not any(len(set(qs)&c)>=2 for c in connected)}
            assert {tuple(i['questions']) for i in trios if i['displayed']}==visible
            for item in inventory:
                if item['type']=='Unique Relationship' and len(item['questions'])==2:
                    qs=set(item['questions'])
                    assert item['displayed']==(not any(qs<=c for c in connected) and not any(qs<=set(t) for t in visible))
            # Removing the newly introduced trios must exactly reconstruct the
            # old inventory, visibility and denominators in every context.
            from data_generation.candidate_analysis import summarize_inventory
            previous=analytics.map_issues([i for i in inventory if i not in trios])
            old=baseline[(baseline.team_id==tid)&(baseline.year==year)].iloc[0]
            assert all(v==old[k] for k,v in summarize_inventory(previous).items())
            totals['raw']+=len(trios);totals['displayed']+=len(visible)
            totals['pairs']+=sum(i['displayed'] and i['type']=='Unique Relationship' and len(i['questions'])==2 for i in inventory)
            totals['progress']+=sum(i['counts_toward_progress'] for i in inventory)
    assert totals=={'raw':457,'displayed':270,'pairs':258,'progress':736}

"""Phase 5 API contracts: presentation metadata, precision and authorized means."""
from test_api import client, login


def test_runtime_hierarchy_names_are_canonical_without_changing_question_membership(client):
    login(client)
    questions=client.get('/api/bootstrap').json()['questions']
    groups={label:[q['id'] for q in questions if q['hierarchy']==label] for label in dict.fromkeys(q['hierarchy'] for q in questions)}
    assert groups=={'Overall Satisfaction':['Q00'],'Basic Needs':['Q01','Q02'],
                    'Individual Contribution':['Q03','Q04','Q05','Q06'],
                    'Teamwork':['Q07','Q08','Q09','Q10'],'Growth':['Q11','Q12']}


def test_heatmap_api_keeps_full_precision_and_team_access_boundary(client):
    login(client)
    scores=client.get('/api/scores',params={'team_id':'WH-O01-T01','year':2026}).json()
    assert len(scores['team_scores'])==11
    assert all(len(t['means'])==13 for t in scores['team_scores'])
    assert any(t['means']['Q00']!=round(t['means']['Q00'],1) for t in scores['team_scores'])
    client.post('/api/access/WH-O01-T02',json={'enabled':True})
    login(client,'WH-O01-T02')
    own=client.get('/api/scores',params={'team_id':'WH-O01-T02','year':2026}).json()
    assert [t['team_id'] for t in own['team_scores']]==['WH-O01-T02']
    assert 'organization_means' not in own
    assert client.get('/api/scores',params={'team_id':'all','year':2026}).status_code==403


def test_all_five_score_notes_categories_reach_existing_generation_path(client,monkeypatch):
    import iq12.main as main
    login(client)
    captured=[]
    def fixture(item,feedback,refresh=False):
        captured.append(item['questions'])
        return {'what_it_means':'Offline route fixture, never an application fallback'}
    monkeypatch.setattr(main.ai(),'generate',fixture)
    groups=[['Q00'],['Q01','Q02'],['Q03','Q04','Q05','Q06'],['Q07','Q08','Q09','Q10'],['Q11','Q12']]
    for qs in groups:
        response=client.post('/api/ai/score-notes',params={'team_id':'WH-O01-T01','year':2026,'questions':','.join(qs)},json={'refresh':False})
        assert response.status_code==200
    assert captured==groups

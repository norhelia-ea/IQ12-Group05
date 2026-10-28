"""Phase 3: presentation, independent progress, feedback and legacy preservation."""
import sqlite3
import stat
import pytest

from iq12.analytics import map_issues
from iq12.contracts import detection_id
from iq12.main import progress_payload
from iq12.preservation import read_legacy_history
from iq12.storage import Store
from test_api import client, login  # isolated SQLite + credential-disabled fixture


def fixture_inventory():
    def item(kind, qs):
        return dict(id=detection_id('WH-O01-T01',2026,kind,qs),type=kind,questions=qs,
                    team_id='WH-O01-T01',year=2026,edges=[],scores={})
    return map_issues([
        item('Connected Weakness',['Q01','Q04','Q06']),
        item('Connected Weakness',['Q01','Q04','Q08']),
        item('Connected Weakness',['Q01','Q04']),
        item('Unique Relationship',['Q01','Q04']),
        item('Unique Relationship',['Q01','Q09']),
        item('Score Difference',['Q01']),
        item('Score Difference',['Q12']),
    ])


def test_progress_counts_global_once_and_each_question_without_parent_aliases():
    items=fixture_inventory()
    run={'inventory':items,'coverage':{f'Q{i:02}':sum(f'Q{i:02}' in x['questions'] for x in items) for i in range(13)}}
    trio=next(i for i in items if i['questions']==['Q01','Q04','Q06'])
    progress=progress_payload(run,{trio['id']:{'addressed':1},'retired':{'addressed':1}})
    assert progress['total']==4 and progress['done']==1
    assert progress['questions']['Q01']=={'total':3,'done':1,'qualified_findings':6}
    assert progress['questions']['Q04']['total']==2
    assert progress['questions']['Q06']['done']==1
    assert progress['questions']['Q08']['done']==0
    assert progress['questions']['Q09']['done']==0
    assert progress['questions']['Q12']['total']==1
    assert progress['questions']['Q00']['total']==0


def test_api_cannot_complete_covered_or_hidden_findings_and_notes_are_independent(client,monkeypatch):
    import iq12.main as main
    login(client)
    run=main.repository().analysis('WH-O01-T01',2026)
    inventory=fixture_inventory()
    monkeypatch.setattr(main.repository(),'analysis',lambda *args:{**run,'inventory':inventory})
    params={'team_id':'WH-O01-T01','year':2026}
    covered=next(i for i in inventory if i['type']=='Score Difference' and i['questions']==['Q01'])
    for item in inventory:
        q={**params,'finding_id':item['id']}
        if not item['counts_toward_progress']:
            assert client.post('/api/status',params=q,json={'addressed':True,'feedback':'Blocked'}).status_code==409
        if not item['displayed']:
            assert client.post('/api/feedback',params=q,json={'feedback':'Blocked'}).status_code==409
    assert main.store().detection_states('WH-O01-T01',2026)=={}
    trio=next(i for i in inventory if i['questions']==['Q01','Q04','Q06'])
    q={**params,'finding_id':trio['id']}
    data=client.post('/api/status',params=q,json={'addressed':True}).json()
    assert data['progress']['done']==1
    for question in trio['questions']:
        assert data['progress']['questions'][question]['done']==1
    covered_q={**params,'finding_id':covered['id']}
    data=client.post('/api/feedback',params=covered_q,json={'feedback':'Score-only context'}).json()
    assert data['progress']['done']==1
    assert data['states'][covered['id']]['feedback']=='Score-only context'
    assert data['states'][covered['id']]['addressed']==0
    assert data['states'][trio['id']]['addressed']==1
    assert all(not data['states'].get(i['id'],{}).get('addressed') for i in inventory if i['id']!=trio['id'])
    client.post('/api/feedback',params=q,json={'feedback':'Relationship context'})
    data=client.post('/api/status',params=q,json={'addressed':False}).json()
    assert data['progress']['done']==0
    assert data['states'][trio['id']]['feedback']=='Relationship context'
    assert main.store().statuses('WH-O01-T01',2026)=={}  # no legacy mutation
    activity=client.get('/api/activity').json()
    assert {r['kind'] for r in activity}=={'completion','feedback'}


def test_private_verified_backup_and_legacy_history_are_preserved(tmp_path):
    path=tmp_path/'existing.sqlite3'
    old=Store(path)
    identity=detection_id('WH-O01-T01',2026,'Unique Relationship',['Q01','Q09'])
    old.update_status(identity,'WH-O01-T01',2026,True,'Legacy shared context','original-manager')
    old.save_generation('original','WH-O01-T01',2026,identity,{'text':'Original output'})
    old.save_messages('WH-O01-T01',2026,identity,'Original question','Original answer')
    with old.db() as db:
        for name in ('progress_v2','feedback_v2','events_v2'):
            db.execute(f'DROP TABLE {name}')
        db.execute('INSERT INTO status_history(issue_id,addressed,feedback,actor,created_at) VALUES (?,?,?,?,?)',
                   ('WH-O01-T01:2026:retired',1,'Orphan history','actor','original time'))
    before=read_legacy_history(path)
    upgraded=Store(path)
    backups=list((tmp_path/'backups').glob('*.sqlite3'))
    assert len(backups)==1
    assert stat.S_IMODE(backups[0].stat().st_mode)==0o600
    assert stat.S_IMODE(backups[0].parent.stat().st_mode)==0o700
    assert read_legacy_history(backups[0])==read_legacy_history(path)==before
    with sqlite3.connect(backups[0]) as backup:
        assert 'progress_v2' not in {r[0] for r in backup.execute('SELECT name FROM sqlite_master')}
    assert upgraded.detection_states('WH-O01-T01',2026)=={}  # identical text ID is not automatically migrated
    assert len(upgraded.legacy_records('WH-O01-T01',2026))==3
    upgraded.update_detection(identity,'WH-O01-T01',2026,'new-manager',feedback='New exact finding note')
    upgraded.update_detection(identity,'WH-O01-T01',2026,'new-manager',addressed=True)
    assert read_legacy_history(path)==before
    assert upgraded.detection_states('WH-O01-T01',2026)[identity]['feedback']=='New exact finding note'
    Store(path)
    assert len(list((tmp_path/'backups').glob('*.sqlite3')))==1


def test_legacy_records_scoped_and_marked_without_affecting_current_progress(client):
    import iq12.main as main
    login(client)
    item=next(i for i in main.repository().analysis('WH-O01-T01',2026)['inventory'] if i['counts_toward_progress'])
    main.store().update_status(item['id'],'WH-O01-T01',2026,True,'Do not assign automatically','coordinator')
    main.store().update_status('WH-O01-T02:2026:retired','WH-O01-T02',2026,True,'Other team','coordinator')
    data=client.get('/api/analysis',params={'team_id':'WH-O01-T01','year':2026}).json()
    assert data['progress']['done']==0 and data['states']=={}
    assert len(data['legacy_records'])==2
    assert all(r['legacy'] and r['issue_id'].startswith('WH-O01-T01:2026:') for r in data['legacy_records'])


def test_upgrade_stops_before_schema_changes_if_backup_verification_fails(tmp_path,monkeypatch):
    import iq12.preservation as preservation
    path=tmp_path/'existing.sqlite3'
    old=Store(path)
    old.update_status('WH-O01-T01:2026:retired','WH-O01-T01',2026,True,'Keep original','actor')
    with old.db() as db:
        for name in ('progress_v2','feedback_v2','events_v2'):
            db.execute(f'DROP TABLE {name}')
    original=path.read_bytes()
    read=preservation.read_legacy_history
    monkeypatch.setattr(preservation,'read_legacy_history',lambda target: read(target) if target==path else preservation.LegacyHistorySnapshot(()))
    with pytest.raises(RuntimeError,match='upgrade stopped'):
        Store(path)
    assert path.read_bytes()==original
    with sqlite3.connect(path) as db:
        names={r[0] for r in db.execute('SELECT name FROM sqlite_master')}
        assert not names & {'progress_v2','feedback_v2','events_v2'}

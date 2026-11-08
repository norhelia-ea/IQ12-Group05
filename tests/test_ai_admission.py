"""Local AI contention contracts; provider fixtures only, never live GWU."""
from test_api import client
from test_v2_notes import flow


def test_cached_note_succeeds_while_uncached_note_waits_without_provider_request(flow):
    c,q,store,service,calls,control=flow
    scope={'team_id':q['team_id'],'year':q['year'],'questions':'Q00'}
    assert c.post('/api/ai/score-notes',params=scope,json={'refresh':False}).status_code==200
    assert len(calls)==1
    service.lock.acquire()
    try:
        cached=c.post('/api/ai/score-notes',params=scope,json={'refresh':False})
        assert cached.status_code==200 and cached.json()['cached'] is True
        busy=c.post('/api/ai/score-notes',params={**scope,'questions':'Q01,Q02'},json={'refresh':False})
        assert busy.status_code==409 and busy.json()['code']=='ai_busy'
        assert busy.headers['Retry-After']=='2'
        assert service.lock.locked() and len(calls)==1
    finally:
        service.lock.release()
    completed=c.post('/api/ai/score-notes',params={**scope,'questions':'Q01,Q02'},json={'refresh':False})
    assert completed.status_code==200 and len(calls)==2
    control['fail']=True
    failure=c.post('/api/ai/score-notes',params={**scope,'questions':'Q11,Q12'},json={'refresh':False})
    assert failure.status_code==503 and 'code' not in failure.json()
    assert 'Retry-After' not in failure.headers and len(calls)==3


def test_chat_admission_is_distinct_from_provider_failure(flow):
    c,q,store,service,calls,control=flow
    service.lock.acquire()
    try:
        result=c.post('/api/ai/chat',params=q,json={'message':'hi'})
        assert result.status_code==409 and result.json()['code']=='ai_busy'
        assert not calls and service.lock.locked()
    finally:
        service.lock.release()

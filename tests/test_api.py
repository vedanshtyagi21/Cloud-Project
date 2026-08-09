from fastapi.testclient import TestClient

from main import app
from session_manager import sessions

client = TestClient(app)
candidate = {"member": {"id": "TEST-1", "name": "Taylor", "jobRole": "Engineer"}, "missions": [{"day": 7, "passed": True, "attempts": 1}, {"day": 8, "passed": True, "attempts": 2}, {"day": 10, "passed": True, "attempts": 1}, {"day": 11, "passed": True, "attempts": 1}], "signals": {}}


def setup_function(): sessions.clear()

def test_health():
    assert client.get('/api/health').json()['status'] == 'ok'

def test_validation_and_invalid_session():
    assert client.post('/api/interview', json={"sessionId":"abc"}).status_code == 422
    assert client.post('/api/interview', json={"sessionId":"abc", "message":"answer"}).status_code == 404
    assert client.post('/api/interview', json={"sessionId":"abc", "candidate":candidate, "message":"no"}).status_code == 422

def test_interview_completion_guards_and_feedback():
    r=client.post('/api/interview',json={"sessionId":"flow-1","candidate":candidate});assert r.status_code==200 and not r.json()['done'] and '?' in r.json()['reply']
    replies=[]
    for n in range(8):
        r=client.post('/api/interview',json={"sessionId":"flow-1","message":f"I would implement retrieval with metrics, retries, monitoring, and explicit trade-offs for example {n}."});replies.append(r.json())
        if r.json()['done']: break
    final=replies[-1];assert final['done'];assert all(k in final['feedback'] for k in ('summary','strengths','gaps','next'))
    state=sessions.get('flow-1');assert len(state['questions'])>=8 and len(state['covered_days'])>=4
    assert client.post('/api/interview',json={"sessionId":"flow-1","message":"more"}).status_code==409

def test_follow_up_uses_answer_and_adapts():
    client.post('/api/interview',json={"sessionId":"follow-1","candidate":candidate})
    weak=client.post('/api/interview',json={"sessionId":"follow-1","message":"vectors"}).json()['reply']
    assert 'You said' in weak
    client.post('/api/interview',json={"sessionId":"strong-1","candidate":candidate})
    strong=client.post('/api/interview',json={"sessionId":"strong-1","message":"I would benchmark recall and latency, monitor failure modes, validate inputs, use retries and explain trade-offs in the architecture."}).json()['reply']
    assert 'failure mode' in strong

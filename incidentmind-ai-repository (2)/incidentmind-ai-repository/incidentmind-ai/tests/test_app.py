from fastapi.testclient import TestClient
from app import main
import pytest
@pytest.fixture
def client(monkeypatch,tmp_path):
    monkeypatch.setenv('DB_PATH',str(tmp_path/'test.db')); monkeypatch.setenv('DEMO_TOKEN','test')
    return TestClient(main.app,headers={'X-Demo-Token':'test'})
def test_health(client): assert client.get('/health').status_code==200
def test_auth(client): assert client.get('/api/incidents',headers={'X-Demo-Token':'wrong'}).status_code==401
def test_validation(client): assert client.post('/api/analyze',json={'service':'','logs':''}).status_code==422
def test_learning(client,monkeypatch):
    stored=[]
    class Fake:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def retain(self,text): stored.append(text)
        def recall(self,query): return stored.copy()
    monkeypatch.setattr(main,'Memory',Fake)
    monkeypatch.setattr(main,'reason',lambda data,memories:{'root_cause':'pool' if memories else 'unknown'})
    payload={'service':'api','logs':'timeout password=abc','memory':False}
    first=client.post('/api/analyze',json=payload).json(); assert first['memories']==[]
    f={'incident_id':first['incident_id'],'root_cause':'pool','resolution':'fix leak','outcome':'successful'}
    assert client.post('/api/feedback',json=f).status_code==200
    assert 'abc' not in stored[0]
    assert client.post('/api/feedback',json=f).status_code==409
    second=client.post('/api/analyze',json={**payload,'memory':True}).json(); assert second['diagnosis']['root_cause']=='pool'
def test_provider_failure(client,monkeypatch):
    def fail(*args): raise RuntimeError('secret')
    monkeypatch.setattr(main,'reason',fail)
    r=client.post('/api/analyze',json={'service':'api','logs':'error','memory':False}); assert r.status_code==502 and 'secret' not in r.text

def test_metrics(client,monkeypatch):
    monkeypatch.setattr(main,'reason',lambda *args:{'root_cause':'unknown'})
    assert client.get('/api/metrics').json()['analyses']==0
    client.post('/api/analyze',json={'service':'api','logs':'timeout','memory':False})
    assert client.get('/api/metrics').json()['analyses']==1

def test_report_ungraded():
    from scripts.report import summarize
    assert summarize([{'memory':True,'seconds':1,'human_correct':None}])['True']['accuracy'] is None

def test_missing_feedback_incident(client):
    assert client.post('/api/feedback',json={'incident_id':'missing','root_cause':'unknown','resolution':'inspect','outcome':'failed'}).status_code==404

def test_reason_requires_groq_key(monkeypatch):
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    with pytest.raises(RuntimeError,match='GROQ_API_KEY'):
        main.reason({'service':'api','logs':'error'},[])

def test_memory_requires_hindsight_key(monkeypatch):
    monkeypatch.delenv('HINDSIGHT_API_KEY',raising=False)
    with pytest.raises(RuntimeError,match='HINDSIGHT_API_KEY'):
        main.Memory()


from fastapi.testclient import TestClient
from app.main import app
from app import advanced
import json

def test_live_ranking(monkeypatch,tmp_path):
    monkeypatch.setenv('DB_PATH',str(tmp_path/'test.db'))
    monkeypatch.setenv('DEMO_TOKEN','test')
    class Fake:
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def recall(self,q):
            return [json.dumps({'source':'synthetic sandbox','scenario':'database','action':'Repair connection leak','outcome':'successful','attempt_id':'1'})]
    monkeypatch.setattr(advanced,'Memory',Fake)
    c=TestClient(app,headers={'X-Demo-Token':'test'})
    s=c.post('/api/lab/start',json={'scenario':'database'}).json()
    p='/api/lab/'+s['id']+'/investigate?live=true&memory='
    assert c.post(p+'false').json()['plans'][0]['action']=='Restart service'
    assert c.post(p+'true').json()['plans'][0]['action']=='Repair connection leak'

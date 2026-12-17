from app.optimization import alternatives
from app.main import app
from fastapi.testclient import TestClient

def test_alternatives():
    paths=alternatives('repair',[])
    assert len(paths)==3 and paths==sorted(paths,key=lambda p:p['cost'])
    assert all(p['steps'][-1]=='Verify health' for p in paths)
    assert alternatives('repair',[{'action':'repair','outcome':'successful'}])[0]['cost']<paths[0]['cost']

def test_workflow(tmp_path,monkeypatch):
    monkeypatch.setenv('DB_PATH',str(tmp_path/'test.db')); monkeypatch.setenv('DEMO_TOKEN','test')
    c=TestClient(app,headers={'X-Demo-Token':'test'})
    s=c.post('/api/lab/start',json={'scenario':'database'}).json(); ident=s['id']
    assert c.post(f'/api/lab/{ident}/investigate').status_code==200
    assert c.post(f'/api/lab/{ident}/recover',json={'action':'Restart service','approved':True}).status_code==200
    assert c.post(f'/api/lab/{ident}/recover',json={'action':s['fix'],'approved':True}).status_code==200
    v=c.post('/api/optimization/compare',json={'scenario':'database'}).json()
    assert v['without_memory'][0]['action']=='Restart service' and v['with_memory'][0]['action']==s['fix']
    assert c.get('/api/optimization/analytics').json()['success_rate']==0.5
    assert len(c.get('/api/optimization/memory?q=failed').json()['records'])==1
    assert TestClient(app).get('/api/optimization/analytics').status_code==401

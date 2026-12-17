from app.intelligence import plan,telemetry
from app.main import app
from fastapi.testclient import TestClient

def test_plan():
 assert plan('repair')['steps']==['Inspect evidence','repair','Verify health']
 assert plan('repair',successes=2)['cost']<plan('repair')['cost']

def test_anomaly():
 assert telemetry([10,10,11,10,50])['anomaly']
 assert not telemetry([10,10,11,10,10])['anomaly']

def test_api(monkeypatch):
 monkeypatch.setenv('DEMO_TOKEN','test'); c=TestClient(app,headers={'X-Demo-Token':'test'})
 assert c.post('/api/intelligence/investigate',json={'scenario':'database'}).status_code==200
 assert c.post('/api/intelligence/investigate',json={'scenario':'bad'}).status_code==422
 assert c.post('/api/intelligence/telemetry',json={'values':[1,2]}).status_code==422
 assert TestClient(app).post('/api/intelligence/telemetry',json={'values':[1,2,3,4,5]}).status_code==401

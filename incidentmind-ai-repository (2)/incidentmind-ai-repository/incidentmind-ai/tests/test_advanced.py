from fastapi.testclient import TestClient
from app.main import app

def test_lab(monkeypatch,tmp_path):
 monkeypatch.setenv('DB_PATH',str(tmp_path/'lab.db')); monkeypatch.setenv('DEMO_TOKEN','test')
 c=TestClient(app,headers={'X-Demo-Token':'test'})
 s=c.post('/api/lab/start',json={'scenario':'database'}).json(); p='/api/lab/'+s['id']
 assert c.post(p+'/recover',json={'action':'Restart service','approved':False}).status_code==403
 assert c.post(p+'/investigate').status_code==200
 assert not c.post(p+'/recover',json={'action':'Restart service','approved':True}).json()['resolved']
 assert c.post(p+'/recover',json={'action':s['fix'],'approved':True}).json()['resolved']
 assert c.post(p+'/recover',json={'action':s['fix'],'approved':True}).status_code==409
 t=c.post('/api/lab/start',json={'scenario':'database'}).json(); q='/api/lab/'+t['id']+'/investigate'
 assert len(c.post(q).json()['local_outcomes'])==2
 assert c.post(q+'?memory=false').json()['local_outcomes']==[]
 assert c.get(p+'/report').json()['resolved']

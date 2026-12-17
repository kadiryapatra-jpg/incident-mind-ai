"""Repeat a synthetic incident; measure actual local ranking at checkpoints."""
import os, tempfile, json
from fastapi.testclient import TestClient
from app.main import app

def run():
    with tempfile.TemporaryDirectory() as d:
        os.environ['DB_PATH']=d+'/curve.db'; os.environ['DEMO_TOKEN']='curve-test'
        c=TestClient(app,headers={'X-Demo-Token':'curve-test'}); rows=[]
        for i in range(1,21):
            s=c.post('/api/lab/start',json={'scenario':'database'}).json(); p='/api/lab/'+s['id']
            off=c.post(p+'/investigate?memory=false').json(); on=c.post(p+'/investigate?memory=true').json()
            action=on['plans'][0]['action']; result=c.post(p+'/recover',json={'action':action,'approved':True}).json()
            if i in (1,5,20): rows.append({'interaction':i,'baseline_top':off['plans'][0]['action'],'learned_top':action,'first_attempt_success':result['resolved'],'prior_outcomes':len(on['ranking_outcomes'])})
            if not result['resolved']: c.post(p+'/recover',json={'action':s['fix'],'approved':True}).raise_for_status()
        return rows
if __name__=='__main__': print(json.dumps(run(),indent=2))

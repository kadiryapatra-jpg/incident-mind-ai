"""Deterministic sandbox, not a production executor."""
import json, uuid, heapq, re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from .main import db, authorize, Memory
import os
router=APIRouter(prefix='/api/lab',dependencies=[Depends(authorize)])
SCENARIOS={
 'database':('Database connection exhaustion','HTTP 503; pool exhausted; active connections 100/100','database','Repair connection leak'),
 'deployment':('Invalid deployment configuration','CrashLoopBackOff; missing environment variable after release','payment','Rollback deployment'),
 'memory':('Application memory leak','OOMKilled; heap growth across requests','orders','Repair memory leak'),
 'network':('Upstream timeout','HTTP 504; upstream latency 5000ms','payment','Restore connectivity'),
 'tls':('Expired TLS certificate','TLS handshake failed; certificate expired','gateway','Renew certificate')}
GRAPH={'database':['payment'],'payment':['gateway','orders'],'orders':['gateway'],'gateway':[]}
def impact(node):
 seen=set(); queue=[node]
 while queue:
  n=queue.pop(0)
  if n not in seen: seen.add(n); queue.extend(GRAPH.get(n,[]))
 return sorted(seen)
def table(c): c.execute('CREATE TABLE IF NOT EXISTS lab (id TEXT PRIMARY KEY, state TEXT)')
def load(c,id):
 table(c); row=c.execute('SELECT state FROM lab WHERE id=?',(id,)).fetchone()
 if not row: raise HTTPException(404,'Unknown incident')
 return json.loads(row[0])
def save(c,s): c.execute('INSERT OR REPLACE INTO lab VALUES (?,?)',(s['id'],json.dumps(s)))
def history(c):
 table(c); return [json.loads(r[0]) for r in c.execute('SELECT state FROM lab')]
def rank(s,prior):
 # Uniform-cost search over a finite virtual recovery graph (A* with h=0).
 actions=[s['fix'],'Restart service','Increase capacity','Inspect configuration']
 heap=[]
 for i,a in enumerate(actions):
  success=sum(x['outcome']=='successful' for x in prior if x['action']==a); fail=sum(x['outcome']=='failed' for x in prior if x['action']==a)
  cost=[4,2,6,8][i]+[2,3,7,5][i]+4*fail-2*success
  heapq.heappush(heap,(max(0,cost),a,i,success,fail))
 return [{'action':a,'cost':cost,'minutes':[4,2,6,8][i],'prior_success':ok,'prior_failure':bad} for cost,a,i,ok,bad in iter(lambda:heapq.heappop(heap) if heap else None,None)]
class Start(BaseModel): scenario:str
class Run(BaseModel): action:str; approved:bool=False
@router.get('/scenarios')
def scenarios(): return [{'key':k,'name':v[0]} for k,v in SCENARIOS.items()]
@router.post('/start')
def start(p:Start):
 if p.scenario not in SCENARIOS: raise HTTPException(422,'Unknown scenario')
 name,logs,node,fix=SCENARIOS[p.scenario]; s={'id':str(uuid.uuid4()),'scenario':p.scenario,'name':name,'logs':logs,'node':node,'fix':fix,'affected':impact(node),'resolved':False,'attempts':[],'investigated':False}
 with db() as c: table(c); save(c,s)
 return s
@router.post('/{id}/investigate')
def investigate(id:str,memory:bool=True,live:bool=False):
 with db() as c:
  s=load(c,id); prior=[a for x in history(c) if x['scenario']==s['scenario'] for a in x['attempts']] if memory else []
  recalled=[]
  if live and memory:
   try:
    with Memory() as m: recalled=m.recall('Sandbox incident '+s['name']+' '+s['logs'])
   except Exception: raise HTTPException(502,'Hindsight recall failed')
  # In live mode, rank using recalled structured sandbox outcomes only.
  remote=[]; seen=set()
  for item in recalled:
   try: record=json.loads(item)
   except (ValueError,TypeError): continue
   if not isinstance(record,dict) or record.get('source')!='synthetic sandbox' or record.get('scenario')!=s['scenario']: continue
   if record.get('outcome') not in ('successful','failed') or not isinstance(record.get('action'),str): continue
   key=record.get('attempt_id') or json.dumps(record,sort_keys=True)
   if key not in seen: remote.append(record); seen.add(key)
  s['investigated']=True; s['plans']=rank(s,remote if live else prior); save(c,s)
 return {'hypothesis':s['name'],'evidence':s['logs'],'affected':s['affected'],'plans':s['plans'],'local_outcomes':prior,'hindsight_memories':recalled,'ranking_outcomes':remote if live else prior,'mode':'hindsight-assisted sandbox' if live else 'local sandbox','risk_index':min(100,40+15*len(s['affected']))}
@router.post('/{id}/recover')
def recover(id:str,p:Run):
 if not p.approved: raise HTTPException(403,'Explicit approval required')
 with db() as c:
  table(c); c.commit(); c.execute('BEGIN IMMEDIATE'); s=load(c,id)
  if s['resolved'] or not s['investigated']: raise HTTPException(409,'Incident resolved or investigation required')
  if p.action not in [x['action'] for x in s['plans']]: raise HTTPException(422,'Action not allowlisted')
  ok=p.action==s['fix']; a={'attempt_id':str(uuid.uuid4()),'action':p.action,'outcome':'successful' if ok else 'failed','retained_hindsight':False}; s['attempts'].append(a); s['resolved']=ok; save(c,s)
 return s
@router.post('/{id}/retain')
def retain(id:str):
 with db() as c:
  table(c); c.commit(); c.execute('BEGIN IMMEDIATE'); s=load(c,id)
  pending=[a for a in s['attempts'] if not a['retained_hindsight']]
  if not pending: raise HTTPException(409,'No pending outcomes')
  try:
   with Memory() as m:
    for a in pending: m.retain(json.dumps({'source':'synthetic sandbox','incident_id':id,'scenario':s['scenario'],'logs':s['logs'],**a})); a['retained_hindsight']=True; save(c,s); c.commit()
  except Exception: raise HTTPException(502,'Hindsight write failed; remote write may need reconciliation')
 return s
@router.get('/history')
def all_history():
 with db() as c: return history(c)
@router.get('/{id}/report')
def report(id:str):
 with db() as c: s=load(c,id)
 return {'incident':s['name'],'evidence':s['logs'],'affected':s['affected'],'attempts':s['attempts'],'resolved':s['resolved'],'source':'synthetic sandbox'}

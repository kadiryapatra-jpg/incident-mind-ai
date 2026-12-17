"""Evidence-driven virtual recovery alternatives and local operational analytics."""
import heapq, math, json
from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from .main import authorize, db, Memory
from .advanced import SCENARIOS, history, impact, rank
router=APIRouter(prefix='/api/optimization',dependencies=[Depends(authorize)])

def alternatives(fix, outcomes):
    # Three distinct paths to verified recovery, with admissible zero heuristic.
    counts=Counter((a['action'],a['outcome']) for a in outcomes)
    def cost(action,base): return max(1,base+4*counts[action,'failed']-2*counts[action,'successful'])
    edges={'start':[('inspect','Inspect evidence',2),('isolate','Isolate affected service',3),('restart','Restart service',cost('Restart service',2))], 'inspect':[('repair',fix,cost(fix,6))], 'isolate':[('repair',fix,cost(fix,4))], 'restart':[('inspect','Inspect after restart',3)], 'repair':[('done','Verify health',1)]}
    q=[(0,'start',[])]; results=[]
    while q:
        g,node,path=heapq.heappop(q)
        if node=='done': results.append({'steps':path,'cost':g}); continue
        for nxt,action,w in edges.get(node,[]): heapq.heappush(q,(g+w,nxt,path+[action]))
    return results

class Compare(BaseModel):
    scenario:str
    live:bool=False

@router.post('/compare')
def compare(p:Compare):
    if p.scenario not in SCENARIOS: raise HTTPException(422,'Unknown scenario')
    name,logs,node,fix=SCENARIOS[p.scenario]; raw=[]; outcomes=[]; seen=set()
    if p.live:
        try:
            with Memory() as m: raw=m.recall(name+' '+logs)
        except Exception: raise HTTPException(502,'Hindsight unavailable; no fallback')
        for item in raw:
            try: a=json.loads(item)
            except (ValueError,TypeError): continue
            if not isinstance(a,dict) or a.get('source')!='synthetic sandbox' or a.get('scenario')!=p.scenario: continue
            if not isinstance(a.get('attempt_id'),str) or not isinstance(a.get('action'),str) or a.get('outcome') not in ('successful','failed') or a['attempt_id'] in seen: continue
            seen.add(a['attempt_id']); outcomes.append(a)
    else:
        with db() as c: outcomes=[a for s in history(c) if s['scenario']==p.scenario for a in s['attempts']]
    return {'mode':'live Hindsight evidence' if p.live else 'local synthetic outcomes','scenario':name,'affected':impact(node),'evidence':outcomes,'raw_recall':raw,'without_memory':rank({'fix':fix},[]),'with_memory':rank({'fix':fix},outcomes),'paths_without_memory':alternatives(fix,[]),'paths_with_memory':alternatives(fix,outcomes),'algorithm':'Uniform-cost enumeration of finite alternative virtual paths (A* with h=0)'}

@router.get('/analytics')
def analytics():
    with db() as c: rows=history(c)
    attempts=[a for s in rows for a in s['attempts']]; successes=sum(a['outcome']=='successful' for a in attempts)
    return {'source':'synthetic sandbox only','incidents':len(rows),'resolved':sum(s['resolved'] for s in rows),'attempts':len(attempts),'successful_attempts':successes,'success_rate':round(successes/len(attempts),4) if attempts else None,'pending_memory_writes':sum(not a['retained_hindsight'] for a in attempts),'by_scenario':dict(Counter(s['scenario'] for s in rows))}

@router.get('/memory')
def explorer(q:str=''):
    if len(q)>200: raise HTTPException(422,'Query too long')
    with db() as c: rows=history(c)
    return {'source':'local sandbox history','records':[{'incident_id':s['id'],'scenario':s['scenario'],**a} for s in rows for a in s['attempts'] if q.casefold() in (s['name']+' '+a['action']+' '+a['outcome']).casefold()][-200:]}

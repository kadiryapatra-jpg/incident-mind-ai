"""Bounded virtual planning and telemetry analysis; never executes infrastructure commands."""
import heapq, math, statistics, time, uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from .main import authorize, db, Memory, reason, clean
from .advanced import SCENARIOS, impact
router=APIRouter(prefix='/api/intelligence',dependencies=[Depends(authorize)])

def plan(fix, failures=0, successes=0):
    # State: evidence checked, fix applied, health verified. All edges positive.
    edges={0:[(1,'Inspect evidence',2),(0,'Restart service',5)],1:[(2,fix,max(1,6+4*failures-2*successes))],2:[(3,'Verify health',1)],3:[]}
    h={0:4,1:2,2:1,3:0}; queue=[(h[0],0,0,[])]; best={0:0}
    while queue:
        _,g,state,path=heapq.heappop(queue)
        if g!=best[state]: continue
        if state==3:return {'steps':path,'cost':g,'algorithm':'A*','verified_in_model':True}
        for nxt,action,cost in edges[state]:
            ng=g+cost
            if ng<best.get(nxt,math.inf):
                best[nxt]=ng; heapq.heappush(queue,(ng+h[nxt],ng,nxt,path+[action]))

def telemetry(values):
    baseline=values[:-1]; mean=statistics.mean(baseline); sd=max(statistics.pstdev(baseline),1.0)
    z=(values[-1]-mean)/sd; slope=(values[-1]-values[-4])/3
    return {'baseline':mean,'z_score':round(z,3),'anomaly':abs(z)>=3,'next_estimate':round(values[-1]+slope,2),'method':'rolling z-score and linear extrapolation; not trained ML'}
class Telemetry(BaseModel):
    values:list[float]=Field(min_length=5,max_length=1000)
@router.post('/telemetry')
def monitor(p:Telemetry):
    if not all(math.isfinite(x) for x in p.values):raise HTTPException(422,'Finite values required')
    return telemetry(p.values)
class Investigate(BaseModel):
    scenario:str
    live:bool=False
    memory:bool=True
@router.post('/investigate')
def investigate(p:Investigate):
    if p.scenario not in SCENARIOS:raise HTTPException(422,'Unknown scenario')
    name,logs,node,fix=SCENARIOS[p.scenario]; recalled=[]; evidence=[]; diagnosis=None
    if p.live:
        try:
            if p.memory:
                with Memory() as m:recalled=m.recall(name+' '+logs)
            diagnosis=reason({'service':node,'logs':logs},recalled)
        except Exception:raise HTTPException(502,'Live provider failed; no simulated fallback')
    import json
    seen=set(); s=f=0
    for raw in recalled:
        try:r=json.loads(raw)
        except (ValueError,TypeError):continue
        if not isinstance(r,dict) or r.get('source')!='synthetic sandbox' or r.get('scenario')!=p.scenario or r.get('action')!=fix or r.get('outcome') not in ('successful','failed'):continue
        key=r.get('attempt_id')
        if not key or key in seen:continue
        seen.add(key); evidence.append(r); s+=r['outcome']=='successful'; f+=r['outcome']=='failed'
    return {'mode':'live reasoning with synthetic scenario' if p.live else 'local simulation','agents':[{'role':'Investigator','output':diagnosis or {'hypothesis':name,'evidence':logs}},{'role':'Impact analyst','output':impact(node)},{'role':'Memory analyst','output':{'recalled':recalled,'ranking_evidence':evidence}},{'role':'Planner','output':plan(fix,f,s)},{'role':'Safety reviewer','output':'Virtual only; human approval required'}], 'causal_hypothesis':{'fault':node,'affected':impact(node),'verified_causality':False}}
@router.get('/providers')
def providers():
    result={}
    try:
        with Memory() as m:m.recall('IncidentMind connectivity check')
        result['hindsight']='reachable'
    except Exception:result['hindsight']='unavailable or unconfigured'
    try:reason({'service':'connectivity-check','logs':'Synthetic test; no incident evidence'},[]);result['groq']='reachable'
    except Exception:result['groq']='unavailable or unconfigured'
    return result

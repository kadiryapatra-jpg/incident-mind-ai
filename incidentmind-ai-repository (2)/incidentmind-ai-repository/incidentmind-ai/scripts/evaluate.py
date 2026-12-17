import json, time, os
from pathlib import Path
from app.main import Memory, reason
if __name__=='__main__':
    if not os.getenv('GROQ_API_KEY','').strip():
        raise SystemExit('GROQ_API_KEY is not configured. Set it in .env before running evaluation.')
    root=Path(__file__).resolve().parent.parent
    results=[]
    for case in json.loads((root/'datasets/evaluation.json').read_text(encoding='utf-8')):
        for enabled in (False,True):
            start=time.monotonic(); data={k:case[k] for k in ('service','logs')}; memories=[]
            if enabled:
                with Memory() as m: memories=m.recall(json.dumps(data))
            answer=reason(data,memories)
            results.append({'case':case['incident_id'],'memory':enabled,'expected':case['root_cause'],'answer':answer,'seconds':round(time.monotonic()-start,2),'retrieved':memories,'human_correct':None})
    (root/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('Review each answer against expected cause; set human_correct before reporting accuracy.')

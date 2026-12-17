"""Summarize manually graded paired evaluation results without inventing scores."""
import json
from pathlib import Path
from statistics import mean

def summarize(rows):
    report={}
    for mode in (False,True):
        group=[r for r in rows if r['memory'] is mode]
        graded=[r for r in group if type(r.get('human_correct')) is bool]
        report[str(mode)]={'cases':len(group),'graded':len(graded),'accuracy':sum(r['human_correct'] for r in graded)/len(group) if group and len(graded)==len(group) else None,'mean_seconds':mean(r['seconds'] for r in group) if group else None}
    return report
if __name__=='__main__':
    path=Path(__file__).resolve().parent.parent/'results.json'
    if not path.exists():
        print('results.json not found. Run "python -m scripts.evaluate" first, then grade human_correct values.')
    else:
        print(json.dumps(summarize(json.loads(path.read_text(encoding='utf-8'))),indent=2))

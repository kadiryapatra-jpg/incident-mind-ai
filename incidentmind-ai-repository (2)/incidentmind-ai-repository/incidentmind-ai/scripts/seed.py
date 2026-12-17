import json, os
from pathlib import Path
from app.main import Memory
if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    if not os.getenv('HINDSIGHT_API_KEY','').strip():
        raise SystemExit('HINDSIGHT_API_KEY is not configured. Set it in .env before seeding.')
    with Memory() as m:
        m.client.create_bank(bank_id=m.bank,name='IncidentMind synthetic incidents')
        for record in json.loads((root/'datasets/historical.json').read_text(encoding='utf-8')):
            m.retain(json.dumps(record)); print(record['incident_id'])

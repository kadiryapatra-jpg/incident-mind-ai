# IncidentMind AI

An AI-powered Incident Response Agent for HackwithHyderabad 4.0. Under the theme **AI Agents That Learn Using Hindsight**, IncidentMind uses Hindsight to recall previous incidents, Groq to propose evidence-based diagnoses, and engineer-confirmed outcomes to inform future recommendations. It does not execute production commands or train model weights.

## Problem statement
Organizations repeatedly spend time investigating infrastructure failures, application crashes, database errors, and network outages. Conventional monitoring can surface failures, but often does not carry verified causes and outcomes forward to help with the next similar incident.

## Proposed solution
IncidentMind combines incident analysis with historical memory. It can analyze supplied incident evidence, optionally recall similar Hindsight memories, produce a probable root cause with supporting evidence and uncertainty, collect engineer-verified outcomes, and retain those outcomes for future recall. Recovery actions in the laboratory are virtual and require explicit approval; no production infrastructure is modified.

## Main objective and USP
The objective is to reduce repeated troubleshooting effort and avoid repeating unsuccessful fixes by learning from incident outcomes. The intended distinction is: **traditional monitoring detects failures; IncidentMind remembers, reasons, recommends, verifies, and learns from failures.** This is the project's goal, not a measured claim of reduced resolution time or improved reliability.

## Capability mapping
| Goal | Current implementation | Scope and limitation |
|---|---|---|
| Detect anomalies and investigate incidents | `/api/intelligence/telemetry`, `/api/intelligence/investigate`, and `/api/analyze` | Telemetry analysis uses values supplied by the user; it is not connected to production monitoring. Live diagnosis requires Groq credentials. |
| Identify probable causes and recall similar incidents | `/api/analyze` uses Groq and optionally Hindsight Recall | Diagnoses are hypotheses grounded in supplied evidence, not verified causes. |
| Recommend and simulate recovery | `/api/lab/*` and `/api/optimization/*` | The recovery lab is a synthetic virtual environment. Rankings and costs are illustrative; recommendations are not production runbooks or guaranteed optimal fixes. |
| Learn from successful and unsuccessful outcomes | `/api/feedback` retains engineer-reported outcomes to Hindsight; the lab can retain synthetic outcomes separately | Feedback is not independently verified. Live memory requires Hindsight credentials and may need time to index. |
| Generate post-mortems and recurring insights | `/api/lab/{id}/report` and `/api/reflect` | Lab reports describe synthetic sandbox activity; Reflect summarizes available Hindsight memories. |
| Preserve memory | Hindsight stores retained memories; SQLite stores local incident and sandbox records | SQLite needs persistent storage on the chosen host to survive redeployments. |

The advanced search algorithms, predictive analytics, and virtual recovery simulation are proposed project extensions, not mandatory organizer requirements. Their results are bounded demonstrations using supplied or synthetic data; they are not production monitoring, calibrated predictions, or evidence of measured MTTR improvement.

## Architecture
```mermaid
flowchart TD
  A[Web dashboard] --> B[FastAPI]
  B --> C[Hindsight Recall]
  B --> D[Groq diagnosis]
  C --> D
  D --> E[Engineer verification]
  E --> F[Hindsight Retain]
  E --> G[SQLite incident history]
  F --> C
  F --> H[Hindsight Reflect]
```
The memory-off baseline skips Recall. Both modes use the same model and prompt. The agent uses a deterministic orchestration workflow rather than autonomous tool calls. All remediation requires human review.

## Quick start
Requires Python 3.11, Git, a Groq account and Hindsight Cloud or a compatible Hindsight server. Download and use [Band AI Desktop](https://www.band.ai) as required by the event. Record your actual use in `docs/SUBMISSION.md`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```
On Windows PowerShell use `.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env`.

Edit `.env`: set `GROQ_API_KEY`, `HINDSIGHT_API_KEY`, the API endpoint copied from Hindsight Cloud Connect, a unique `HINDSIGHT_BANK_ID`, and a strong `DEMO_TOKEN`. Never commit `.env`. The event document lists promo code `MEMHACK1218` for $50 credits after registration; verify availability.

```bash
python -m scripts.seed
python -m uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 and enter the demo token. API documentation: http://127.0.0.1:8000/docs. Seeding is intended for a fresh dedicated bank; rerunning may duplicate memories. Wait for Hindsight indexing if retrieval is initially empty.

## Demo
1. Analyze the payment API example without memory, then with memory. Inspect actual retrieved evidence and uncertainty.
2. Enter a confirmed root cause and attempted resolution; select successful, failed or partial. Submit feedback.
3. Analyze a similar incident in a fresh browser session. Inspect whether the new memory is retrieved.
4. Run Reflect to summarize recurring failures and prevention ideas.
5. Show measured evaluation results, not invented accuracy.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /health | Process health and credential presence |
| POST | /api/analyze | Analyze incident, optionally recall memories |
| POST | /api/feedback | Retain engineer-reported outcome |
| GET | /api/incidents | Local incident history |
| GET | /api/reflect | Historical synthesis |

Protected endpoints accept `X-Demo-Token`. Empty DEMO_TOKEN disables protection for local development only. Health is not a provider connectivity check.

## Evaluation and testing
```bash
python -m pytest -q
python -m scripts.evaluate
```
Evaluation writes paired outputs and latency to `results.json`. Manually judge root cause correctness against the expected label, preferably blind to memory mode; report correct/total for each mode. The 100 historical and 30 evaluation fixtures are synthetic variations of seven templates, not independent production incidents. This is a smoke benchmark, not proof of generalization or MTTR improvement. Never seed evaluation cases. Add independently authored ambiguous and novel incidents before making accuracy claims.

## Deployment
Use the included Dockerfile or Render Blueprint (`render.yaml`). Set credentials and a strong demo token in the host dashboard. The UI is served by FastAPI, so no separate frontend host is necessary. Configure a persistent volume and set DB_PATH to a file on that volume if local history must survive redeployment. Hindsight Cloud retains memory separately. Use one instance for this SQLite MVP. No live deployment has been performed.

### Netlify deployment

Netlify hosts the static dashboard and proxies API requests to the FastAPI backend. Netlify does not run this Python application as a regular Netlify Function.

1. Deploy the backend first using the included Dockerfile/Render Blueprint (or another Python host). Set the service root to the directory containing this README and Dockerfile. Configure `GROQ_API_KEY`, `HINDSIGHT_API_KEY`, `HINDSIGHT_BASE_URL`, `HINDSIGHT_BANK_ID`, and a strong `DEMO_TOKEN` on the backend. Confirm its `/health` endpoint responds.
2. In Netlify, import the repository. Set the package/base directory to the directory containing this `netlify.toml` (leave it blank if that is the repository root). The publish directory is `app/static`; no build command is needed.
3. In Netlify site environment variables, set `API_BASE_URL` to the backend origin, for example `https://your-service.onrender.com` (no path suffix), and ensure its scope includes **Functions**.
4. Trigger a fresh deploy after saving the environment variable. Netlify deploys edge functions as part of the site deployment.

The Netlify Edge Function proxies `/api/*`, `/health`, `/docs`, and `/openapi.json`. The frontend continues to use same-origin API URLs. For local `netlify dev`, set `API_BASE_URL` in the ignored `.env` file to `http://127.0.0.1:8000` and run the FastAPI server separately. The Python backend remains responsible for API keys and SQLite data. Configure persistent storage or a hosted database on the backend if incident history must survive redeployments.

## Security and limitations
Use synthetic or sanitized logs only. Regex redaction is best-effort, not a comprehensive DLP system. Retrieved text and logs are untrusted; prompt instructions reduce but do not eliminate injection risk. AI hypotheses require human verification. The shared demo token is not enterprise authentication. Feedback is engineer-reported, not independently verified. Memory writes and local database updates are not atomic across systems; check provider state before retrying a failed write. Provider credentials and live SDK compatibility must be tested before submission. No autonomous remediation, production monitoring, or measured MTTR claims are included.

## Repository layout
- `app/`: API, agent orchestration, Hindsight adapter and browser UI.
- `datasets/`: synthetic historical and evaluation fixtures.
- `scripts/`: bank setup, seeding and paired evaluation.
- `tests/`: local tests with mocked external providers.
- `docs/`: roadmap, submission checklist and verification record.
- `.github/workflows/`: CI test workflow.

## Official resources
- [Hindsight](https://hindsight.vectorize.io/)
- [Hindsight Python SDK](https://hindsight.ai/oss/sdks/python)
- [Hindsight Cloud](https://ui.hindsight.vectorize.io)
- [Band AI](https://www.band.ai)
- [Groq](https://groq.com/)

See `docs/SUBMISSION.md` for mandatory deliverables. This repository is a hackathon MVP, not a completed event submission.

## Version 2 additions
The dashboard includes actual local operational counts via `/api/metrics`. These counts are not accuracy or MTTR measurements. After manually grading `results.json`, run `python -m scripts.report` for paired accuracy and latency summaries; accuracy remains null until every case in a mode is graded. SQLite connections are closed after use and feedback submissions are serialized to reduce duplicate writes. Remote memory and SQLite still cannot commit atomically.

## V4 guided laboratory (new)
Open http://localhost:8000/lab.html after starting uvicorn. No API keys needed for the local synthetic laboratory. The original live analyzer at `/` requires Groq and Hindsight credentials. The laboratory uses SQLite persistent outcomes, BFS dependency impact and a priority queue ranking of one-step recovery candidates (not a full multi-step A* planner). The cost model is illustrative; lower is better. Prior failures add cost and successes reduce cost. Live Hindsight recall is displayed separately and does not drive the laboratory ranking; the original analyzer passes Hindsight recall to Groq. Retain sandbox outcomes explicitly with the Hindsight button; use a separate bank for synthetic data. No real infrastructure is modified. Risk scores are heuristic, not calibrated predictions. Five scenarios are included. Run tests with `python -m pytest -q`.

### Beginner demo
Inject database failure, investigate, authorize Restart service (fails), then Repair connection leak (succeeds). Repeat the incident and compare memory on/off costs. Retain outcomes to Hindsight when configured. Use the original analyzer for the actual LLM + Hindsight comparison. Open post-mortem and history. For public deployment configure a strong DEMO_TOKEN and persistent disk; do not enter real secrets or production logs. This is a single-team prototype, not multi-tenant production software.

## Final edition: start here
On Windows double-click `start.bat`; on Linux/macOS run `sh start.sh`. Open http://localhost:8000/lab.html. For live use, edit `.env` with your actual Hindsight Cloud endpoint and keys, Groq key, unique bank ID and strong demo token. Restart after editing. Initialize the dedicated bank using `python -m scripts.seed` from the activated virtual environment (once only). Use a separate bank for experiments if needed.

### Final memory experiment
Inject database failure, investigate, authorize Restart service (fails), investigate again, authorize Repair connection leak (succeeds). In live mode select Hindsight, click Retain outcomes in Hindsight, wait for indexing, inject a new incident and compare memory OFF/ON. Live sandbox ranking uses only recalled, parseable JSON outcomes with matching scenario and synthetic source; if Hindsight returns transformed text instead of JSON, those records are displayed but excluded from ranking. Live analyzer separately uses recalled evidence in Groq reasoning. Do not confuse local simulation with verified Hindsight performance.

Run `python -m pytest -q` (install requirements-dev.txt first). Run `python -m scripts.learning_curve` for a reproducible local 1/5/20 interaction experiment. Actual local results are in `docs/LOCAL_LEARNING_RESULTS.json`. Run `python -m scripts.evaluate` for paired live LLM evaluation, manually grade results.json, then `python -m scripts.report`. No live accuracy claimed.

## Submission gate
Read docs/HACKATHON_GUIDE.md and docs/FINAL_CHECKLIST.md. Live credentials, Band AI desktop use, publishing, recording and the separate official content guide remain participant responsibilities. No production recovery commands are executed. The lab uses one-step cost ranking, not full multi-step A*.

## Intelligence extension
Open `/intelligence.html` after startup. The new endpoints provide a bounded multi-step A* planner, role-separated investigation workflow, evidence-linked Hindsight scoring, live provider connectivity checks, and rolling z-score anomaly detection with simple extrapolation. These are synthetic scenario tools, not autonomous agents, trained ML, or production monitoring. The A* graph is deliberately small; its heuristic is admissible for the specified positive edge costs. Use `/lab.html` for approved virtual execution. No real infrastructure commands are executed.

## Optimized edition
Open `/command.html` for the new command center. Start in the recovery lab, deliberately try a failed restart, then the correct repair. Compare memory OFF and ON in the command center. The comparison uses identical scenario costs and either local outcomes or structured live Hindsight recall (no silent fallback). Alternative virtual paths are enumerated using uniform-cost search (A* with zero heuristic); they are not production runbooks. The memory explorer searches local outcomes, and analytics report observed sandbox counts rather than estimated business savings. Export the latest result as JSON. All endpoints use the existing demo-token protection. Live credentials and the separate content guide remain required for full event verification. No new trained models or autonomous production execution are claimed.

Local verification: 15 pytest tests passed, including the failed-restart/repair comparison, analytics, search and authorization. External providers are not live-tested.

## HackwithHyderabad 4.0 team

Avanthi Institute of Engineering and Technology

- K JYOTIRADITYA PATRA
- Katamuri tarunasri
- Korada neeraja
- Kanchipati tejasree
- Patcharu sandeep

See `docs/SUBMISSION.md` for outstanding verification and submission tasks.

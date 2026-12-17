# HackwithHyderabad 4.0 checklist
Mandatory: Hindsight integration and Band AI desktop (https://www.band.ai). Open this repository in Band AI and use it during development. Hindsight cloud https://ui.hindsight.vectorize.io; documentation https://hindsight.vectorize.io/. The supplied problem statement advertises promo MEMHACK1218 after registration; eligibility not verified. Groq recommended model openai/gpt-oss-120b; provider errors are surfaced safely.

## Demo story (60 seconds)
A payment API fails. Show generic live analysis without memory, then recall historical evidence with memory. In the sandbox demonstrate a failed restart, successful repair, and repeat the scenario with changed recovery costs. Show Hindsight retain/recall/reflect in live mode. Do not represent synthetic metrics as production results.

## Learning curve
Capture results at interactions 1, 5, 20 using the same held-out cases and model settings; record recalled evidence, correctness (human graded), latency and recovery ranking. Do not claim improvement until measured. Use the included historical/evaluation data and scripts. Keep evaluation examples separate from the seed bank.

## Submission
GitHub clean documented repository; demo video; live project demo; explanation of Hindsight; each member must publish article, social post and video following the separate official content guide (not supplied). Suggested article: problem, architecture, memory evidence, measured results, limitations. Suggested social post: incident story and demo link. Suggested video: before/after memory and safe recovery. Verify official guide before publishing.

## Judging
Innovation 30%: recovery ranking and virtual failure lab. Hindsight 25%: live retain/recall/reflect and comparison. Technical 20%: API, tests, error handling. UX 15%: guided lab. Impact 10%: incident response workflow. No scores or real-world performance claimed.

# Verification record
Local command: `python -m pytest -q` — 5 passed.
Tests cover health, demo token authorization, input validation, mocked feedback/recall loop, redaction, duplicate feedback and provider failure.
External providers were mocked; no real Hindsight or Groq credentials were available. Docker build, cloud deployment, Band AI usage and live evaluation were not verified. Dependency ranges are not a reproducible lockfile. The SDK methods follow the official Python documentation.

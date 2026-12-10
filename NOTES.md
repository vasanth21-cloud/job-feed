# NOTES
**What broke:** (1) `normalize_city` looked up aliases case-sensitively, so "Bangalore"/"PUNE" slipped through; (2) `min_years` took the LAST number, so "0-2 yrs" and "1-3 years" read as 2 and 3 and fresher posts vanished; (3) `dedupe` compared raw strings, so case/city-spelling variants stayed duplicated.
**What I changed:** alias keys are lowercase and lookups lowercase the input; `min_years` uses the first (lowest) number; `dedupe` keys on casefolded company + title + normalized city (URL ignored, so `utm_` params don't matter).
**Added:** `search(jobs, city, role_contains, fresher_only=True)` in `jobfeed/feed.py` (alias-aware city, case-insensitive title match, newest first) and `GET /jobs?city=&q=` in `app.py` (Flask, returns `{count, jobs}`).
**Extras:** `conftest.py` so plain `pytest -q` works; 12 new tests; `Procfile` + `requirements.txt` for Render/Railway; `load()` uses an absolute path.
**Threw away:** stripping `utm_` params from output URLs (changes data, wasn't asked); fuzzy city matching and pagination (scope creep); a frontend (one track only).

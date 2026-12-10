# job-feed

Small Python job feed: cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.

```bash
pip install -r requirements.txt pytest
pytest -q                      # 15 tests
python app.py                  # http://localhost:5000/jobs?city=Pune&q=analyst
```

API: `GET /jobs?city=<city>&q=<title text>&fresher_only=true|false` -> `{"count": N, "jobs": [...]}` newest first.
Library: `from jobfeed.feed import search; search(jobs, city="Pune", role_contains="analyst")`.

Deploy (Render): New Web Service -> build `pip install -r requirements.txt` -> start `gunicorn app:app`.
See `NOTES.md` for what broke and what changed.

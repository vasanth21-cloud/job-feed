"""HTTP API for the fresher job feed.

    GET /jobs?city=Pune&q=analyst
        city   optional, city filter (aliases/case handled)
        q      optional, case-insensitive substring of the job title
        fresher_only  optional, "true" (default) or "false"
    -> 200 JSON {"count": N, "jobs": [...]} sorted newest first

    GET /  and  GET /health  -> small status payloads (handy for deploy checks)

Run locally:  python app.py          (or: flask --app app run)
Production:   gunicorn app:app
"""
import os

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
app.json.sort_keys = False  # keep job fields in their natural order

# The data file is static, so load it once at startup instead of per request.
JOBS = load()

_FALSE = {"false", "0", "no", "off"}


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").strip().lower() not in _FALSE
    results = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    return jsonify(count=len(results), jobs=results)


@app.get("/health")
def health():
    return jsonify(status="ok", total_posts=len(JOBS))


@app.get("/")
def index():
    return jsonify(
        name="job-feed",
        try_it="/jobs?city=Pune&q=analyst",
        params={"city": "optional", "q": "optional", "fresher_only": "true|false"},
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

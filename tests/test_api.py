from app import app

client = app.test_client()


def test_jobs_endpoint_filters_and_sorts():
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data["count"] == len(data["jobs"])
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data["jobs"])
    dates = [j["posted_on"] for j in data["jobs"]]
    assert dates == sorted(dates, reverse=True)


def test_jobs_endpoint_without_params_and_fresher_toggle():
    base = client.get("/jobs").get_json()["count"]
    everything = client.get("/jobs?fresher_only=false").get_json()["count"]
    assert 0 < base < everything


def test_unknown_city_is_empty_not_error():
    r = client.get("/jobs?city=Atlantis")
    assert r.status_code == 200 and r.get_json() == {"count": 0, "jobs": []}


def test_health():
    assert client.get("/health").get_json()["status"] == "ok"

from jobfeed.feed import load, search, fresher_feed, min_years, normalize_city


def jobs():
    return load()


def test_defaults_return_only_freshers_newest_first():
    res = search(jobs())
    assert res and all(min_years(j["experience"]) <= 1 for j in res)
    dates = [j["posted_on"] for j in res]
    assert dates == sorted(dates, reverse=True)


def test_city_filter_handles_case_and_aliases():
    a = search(jobs(), city="bangalore")
    b = search(jobs(), city="BENGALURU")
    assert a and a == b
    assert {j["city"] for j in a} == {"Bengaluru"}


def test_role_contains_is_case_insensitive():
    res = search(jobs(), role_contains="ANALYST")
    assert res and all("analyst" in j["title"].lower() for j in res)


def test_combined_filters():
    res = search(jobs(), city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in res)


def test_fresher_only_false_includes_experienced_posts():
    all_posts = search(jobs(), fresher_only=False)
    assert len(all_posts) > len(search(jobs()))
    assert any(min_years(j["experience"]) > 1 for j in all_posts)


def test_no_match_and_empty_filters():
    assert search(jobs(), city="Atlantis") == []
    assert search(jobs(), city="", role_contains="") == search(jobs())
    assert search([]) == []


def test_range_posts_are_no_longer_missed():
    sample = [{"company": "A", "title": "Dev", "city": "pune", "experience": "0-2 yrs",
               "posted_on": "2026-01-01", "url": "u"}]
    assert len(fresher_feed(sample)) == 1


def test_feed_has_no_duplicates_after_cleaning():
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in search(jobs())]
    assert len(keys) == len(set(keys))
    assert normalize_city("Gurgaon") == "Gurugram"

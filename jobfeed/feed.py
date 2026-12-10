"""Tiny job feed for freshers.

Reads ``data/jobs.json``, cleans it (city names, duplicates, experience
ranges) and filters it down to posts a fresher can apply to.

Public API (names are stable, do not rename):
    load, normalize_city, min_years, is_fresher, dedupe, fresher_feed, search
"""
import json
import os
import re

# Absolute path so load() works no matter where the process is started from
# (pytest, gunicorn, a notebook...).
DEFAULT_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json"
)

# Keys are LOWERCASE on purpose: lookups lowercase the input first, so
# "Bangalore", "bangalore" and "BANGALORE" all hit the same entry.
CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path=DEFAULT_DATA_PATH):
    """Return the raw list of job dicts from a JSON file."""
    with open(path) as f:
        return json.load(f)


def normalize_city(city):
    """Return the canonical display name for a city.

    BUG FIX #1: the alias lookup used the raw string, so only the exact
    lowercase spelling matched ("Bangalore" was left as "Bangalore").
    We now lowercase before the lookup and fall back to Title Case, which
    also folds "PUNE" / "pune" into "Pune".
    """
    c = (city or "").strip()
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts.

    'Fresher' / 'Internship' = 0. Returns None if no number can be found.

    BUG FIX #2: this used ``nums[-1]`` (the LAST number), so "0-2 yrs"
    was judged as 2 and "1-3 years" as 3, which hid valid fresher posts.
    The lowest number in a range is always the first one.
    """
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years of experience."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _dedupe_key(job):
    """Identity of a post: company + title + city, ignoring case/spacing.

    The city goes through ``normalize_city`` so "bangalore", "Bangalore" and
    "Bengaluru" count as the same place. The URL is deliberately NOT part of
    the key, so tracking params like ``?utm_source=feed`` cannot make one post
    look like two.
    """
    return (
        " ".join(job["company"].split()).casefold(),
        " ".join(job["title"].split()).casefold(),
        normalize_city(job["city"]).casefold(),
    )


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    BUG FIX #3: the key was built from raw strings, so differences in letter
    case ("Data Analyst" vs "DATA ANALYST", "Pune" vs "pune") kept duplicates.
    The first occurrence wins and original order is preserved.
    """
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    """Deduplicated, city-normalized posts that accept freshers."""
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the feed and return it newest first.

    Args:
        jobs: raw list of job dicts (e.g. from ``load()``).
        city: optional city filter. Aliases and case are handled, so
            "bangalore", "Bengaluru" and "BENGALURU" are all equal.
            ``None`` or ``""`` means any city.
        role_contains: optional case-insensitive substring matched against
            the job title (e.g. "analyst"). ``None`` or ``""`` means any.
        fresher_only: if True (default) keep only fresher-friendly posts.
            If False, still clean and dedupe but keep every experience level.

    Returns:
        A new list of dicts (cities normalized), sorted by ``posted_on``
        descending. Posts with the same date keep their original order.
        Unknown cities / no matches give ``[]``.
    """
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city and city.strip():
        wanted = normalize_city(city)
        results = [j for j in results if j["city"] == wanted]

    if role_contains and role_contains.strip():
        needle = role_contains.strip().casefold()
        results = [j for j in results if needle in j["title"].casefold()]

    # ISO dates (YYYY-MM-DD) sort correctly as plain strings.
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)

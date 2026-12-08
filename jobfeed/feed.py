"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}
_TRACKING_KEYS = {"fbclid", "gclid", "ref", "referrer"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Normalize city aliases and casing while preserving canonical names."""
    if city is None:
        return ""
    cleaned = " ".join(str(city).strip().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    if not nums:
        return None
    smallest = min(map(float, nums))
    return int(smallest) if smallest.is_integer() else smallest


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    """Remove common tracking parameters for stable duplicate comparisons."""
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.casefold().startswith("utm_") and key.casefold() not in _TRACKING_KEYS
    ]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path.rstrip("/"), urlencode(sorted(query)), ""))


def dedupe(jobs):
    """Remove repeated posts by case-insensitive company, title and city."""
    seen, out = set(), []
    for job in jobs:
        company = " ".join(str(job.get("company", "")).split()).casefold()
        title = " ".join(str(job.get("title", "")).split()).casefold()
        city = normalize_city(job.get("city")).casefold()
        # The documented identity is company + title + city. A canonical URL
        # provides a stable fallback when one or more identity fields are absent.
        if company and title and city:
            key = (company, title, city)
        else:
            key = (company, title, city, _canonical_url(job.get("url")))
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def _posted_key(job):
    """Return a sortable date; undated or malformed posts sort last."""
    value = job.get("posted_on")
    try:
        return date.fromisoformat(str(value)[:10]).toordinal()
    except (TypeError, ValueError):
        return -1


def fresher_feed(jobs):
    # Filter first so a non-fresher duplicate cannot hide a fresher-eligible post.
    eligible = [job for job in jobs if is_fresher(job)]
    return [dict(job, city=normalize_city(job.get("city"))) for job in dedupe(eligible)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role text; return newest posts first."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city"))) for job in dedupe(jobs)
    ]
    if city and str(city).strip():
        wanted_city = normalize_city(city).casefold()
        results = [job for job in results if normalize_city(job.get("city")).casefold() == wanted_city]
    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().casefold()
        results = [job for job in results if needle in str(job.get("title", "")).casefold()]
    return sorted(results, key=_posted_key, reverse=True)

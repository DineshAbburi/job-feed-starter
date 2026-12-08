from jobfeed.feed import search


def test_search_filters_city_role_and_sorts_newest_first():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-01-01"},
        {"company": "B", "title": "Business Analyst", "city": "Pune", "experience": "1-3 years", "posted_on": "2026-02-01"},
        {"company": "C", "title": "Data Analyst", "city": "Mumbai", "experience": "5+ years", "posted_on": "2026-03-01"},
    ]
    results = search(jobs, city="PUNE", role_contains="analyst")
    assert [job["company"] for job in results] == ["B", "A"]
    assert all(job["city"] == "Pune" for job in results)


def test_search_can_include_non_fresher_roles():
    jobs = [
        {"company": "A", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-03-01"},
    ]
    assert len(search(jobs, fresher_only=False)) == 1
    assert search(jobs, fresher_only=True) == []

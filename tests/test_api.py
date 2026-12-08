from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_jobs_endpoint_filters_and_returns_json():
    response = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert response.status_code == 200
    jobs = response.json()
    assert jobs
    assert all(job["city"] == "Pune" for job in jobs)
    assert all("analyst" in job["title"].lower() for job in jobs)
    assert all(
        jobs[index]["posted_on"] >= jobs[index + 1]["posted_on"]
        for index in range(len(jobs) - 1)
    )


def test_health_endpoint():
    assert client.get("/health").json() == {"status": "ok"}

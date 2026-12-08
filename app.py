"""HTTP API for the job feed. Run with: uvicorn app:app --reload"""
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

app = FastAPI(title="Fresher Job Feed", version="1.0.0")
DATA_PATH = Path(__file__).parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="City to filter by"),
    q: str | None = Query(default=None, description="Case-insensitive role search"),
):
    """Return fresher jobs, optionally filtered by city and role."""
    jobs = load(str(DATA_PATH))
    return search(jobs, city=city, role_contains=q, fresher_only=True)


@app.get("/health")
def health():
    return {"status": "ok"}

# Job Feed API

A small Python job feed built from 325 fictional job posts. It cleans city names,
identifies fresher-eligible roles, removes duplicates, and exposes a searchable
JSON API.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

## Endpoints

- `GET /jobs` — fresher jobs, newest first.
- `GET /jobs?city=Pune&q=analyst` — filter by city and case-insensitive role text.
- `GET /health` — service health check.
- `GET /docs` — interactive API documentation.

## Tests

```bash
pytest -q
```

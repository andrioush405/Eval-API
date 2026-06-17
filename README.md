# Eval API

A model-evaluation backend that serves the same data two ways: a REST API and a GraphQL API, over one database. You post a prompt with two model answers, raters say which is better, and the service tracks win rates. Built with FastAPI, Strawberry, SQLAlchemy, and Alembic.

The reason both APIs exist is the point of the project. REST and GraphQL sit on the same SQLAlchemy models and the same service layer, so there's no second copy of the logic to keep in sync. Adding an endpoint to one doesn't fork the behavior of the other.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head        # create the schema
uvicorn app.main:app --reload
```

REST lives at the root, GraphQL at `/graphql` (with the GraphiQL explorer in a browser).

A REST round trip:

```bash
curl -X POST localhost:8000/evaluations -H "Content-Type: application/json" \
  -d '{"prompt":"Explain a deadlock","model_a":"atlas","response_a":"Two locks waiting on each other.","model_b":"orion","response_b":"A lock thing."}'

curl localhost:8000/stats
```

The same thing in GraphQL:

```graphql
mutation {
  createEvaluation(input: {
    prompt: "Explain a deadlock"
    modelA: "atlas", responseA: "Two locks waiting on each other."
    modelB: "orion", responseB: "A lock thing."
  }) { id }
}

query { stats { total counts aWinRate } }
```

## Tests

```bash
pytest
```

Twelve tests across three files. `test_rest.py` and `test_graphql.py` drive the two surfaces through a `TestClient`, both pointed at the same throwaway SQLite database per test. `test_services.py` checks the stats math and the cascade delete directly against a session. The suite covers the things that actually break: validation rejections, the 404 path, a bad enum value, and the win-rate edge cases.

## How it's built

**One service layer.** Everything in `services.py` takes a session and does one job. The REST routes in `rest.py` and the GraphQL resolvers in `graphql_api.py` both call it. The `Verdict` enum is defined once and reused by SQLAlchemy, Pydantic, and Strawberry, so the four-way agreement can't drift.

**Validation at the edge.** REST bodies are Pydantic models with length limits, so a bad payload fails with a 422 before any handler runs. GraphQL inputs are typed Strawberry inputs that reject unknown fields and bad enum values the same way.

**Error handling.** Services raise `NotFoundError`. In REST a single exception handler turns that into a 404 with a clean JSON body; in GraphQL it surfaces as a proper error in the response.

**Security.** Write endpoints and mutations run an API-key check. Set `EVAL_API_KEY` and the service expects it in an `X-API-Key` header; leave it unset and auth stays off for local work.

**Schema and queries.** Ratings cascade-delete with their evaluation, the foreign key is indexed, and list queries use `selectinload` so reading evaluations with their ratings is two queries, not one per row.

## Migrations

Alembic owns the schema. The initial migration in `migrations/versions` creates both tables; `env.py` reads the database URL from app settings, and batch mode is on so SQLite can handle `ALTER TABLE` in future migrations. The URL comes from `EVAL_DATABASE_URL`, which defaults to a local SQLite file but takes a Postgres DSN without any code change.

## Notes

The store is SQLite out of the box so it runs with nothing else installed. Pointing it at Postgres is one environment variable. Cursor-based pagination on the list endpoints and per-rater identity (to measure agreement, not just the aggregate) are the next things I'd add.

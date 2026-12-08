# Cloud Delivery Lab

A deliberately small appointments API for practising the delivery path end to end: a
tested Python service, packaged in Docker, provisioned with Terraform and shipped by
GitHub Actions without stored cloud keys. The product is trivial on purpose; the point is
the pipeline and the decisions behind it.

**Synthetic data only.** The domain is healthcare-flavoured (patients, appointments) to
practise handling sensitive data, but this repo and every environment built from it must
never hold real patient data.

## What's here (phase 1)

- **API:** FastAPI + SQLAlchemy 2 + Alembic on PostgreSQL 18.
  - `GET /health/live`, `GET /health/ready` (checks the database, 503 if unreachable)
  - `POST /patients`, `GET /patients/{id}` (UUID ids, so records aren't enumerable)
  - `POST /appointments`, `GET /appointments?patient_id=…`, `POST /appointments/{id}/cancel`
  - Double-booking is prevented by a partial unique index in the database, so two
    concurrent requests can't both win. Cancelling frees the slot.
- **Tests:** pytest against a real Postgres built by the real migrations, plus
  `alembic check` so the models and migrations can't drift.
- **Docker:** multi-stage image, locked dependencies, non-root user. Migrations are a
  separate step, never part of container startup.
- **CI:** GitHub Actions with lint, a Python 3.12–3.14 test matrix with a Postgres service,
  and an image build. Least-privilege token, SHA-pinned actions kept current by Dependabot.

## Run it locally

```bash
docker compose up -d --wait db
uv sync
uv run pytest
```

Run the API in Docker:

```bash
docker compose --profile app build api
docker compose run --rm api alembic upgrade head
docker compose --profile app up -d api
curl localhost:8000/health/ready
```

API docs at http://localhost:8000/docs.

## Roadmap

- [x] FastAPI service, Dockerfile, tests
- [x] GitHub Actions CI (matrix, cache, lint, test)
- [ ] Terraform on AWS: network, ECS Fargate, RDS, remote state
- [ ] OIDC deploy workflow with an approval gate
- [ ] Auth with two roles, audit log of record access, PHI-free logging
- [ ] Port the infrastructure to Azure and write up the differences

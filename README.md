# StreamBoard

**StreamBoard** is a polished, lightweight real-time dashboard for ingesting, normalizing, and visualizing live event streams (webhooks, Kafka, Redis Pub/Sub) and time-series KPIs for property/rent management. It is designed to work alongside RentFlow/EventFlow but is a fully standalone, open-source project.

---

## Features

- **Real-time event ingestion** via webhooks, batch, or CSV.
- **Live dashboard**: event stream, KPI cards, time-series charts, lease/payment tables.
- **Filtering, drill-down, and detail panels** for events and leases.
- **Exports**: streaming CSV and on-demand XLSX.
- **Simple alerting**: rule management and triggered alert listing.
- **WebSocket**: live events and metrics, with Redis Pub/Sub or in-process fallback.
- **Authentication**: JWT for UI, API-key for webhooks.
- **Health and metrics endpoints** for monitoring.
- **Worker**: Celery + Redis for scheduled aggregates, alert evaluation, and exports.
- **PostgreSQL** for relational data.
- **Docker Compose** for local dev and production parity.
- **Tests**: backend (pytest), frontend (vitest), e2e (Playwright example).
- **CI**: GitHub Actions for lint, test, and build.

---

## Architecture

- **Backend**: FastAPI, SQLAlchemy, Alembic, Uvicorn, Celery, Redis, PostgreSQL
- **Frontend**: React, Vite, TypeScript, Recharts
- **Worker**: Celery + Redis
- **Exports**: pandas, openpyxl, StreamingResponse
- **DevOps**: Docker, Docker Compose, Makefile, GitHub Actions

---

## Quickstart

### 1. Clone and configure

```sh
git clone https://github.com/your-org/streamboard.git
cd streamboard
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Edit `.env` files as needed (see below for variables).

### 2. Build and run all services

```sh
docker compose up --build
```

Or use Makefile:

```sh
make up
```

- Backend: http://localhost:8000
- Frontend: http://localhost:5173

### 3. Apply migrations and seed data

```sh
make migrate
make seed
```

### 4. Run worker

```sh
make worker
```

### 5. Run tests

```sh
make test
```

---

## Environment Variables

### Backend (`backend/.env`)

```
STREAMBOARD_DB_URL=postgresql+asyncpg://postgres:postgres@db:5432/streamboard
STREAMBOARD_REDIS_URL=redis://redis:6379/0
STREAMBOARD_SECRET_KEY=supersecretkey
STREAMBOARD_WEBHOOK_API_KEY=changeme
STREAMBOARD_JWT_ALGORITHM=HS256
STREAMBOARD_JWT_EXPIRE_MINUTES=60
STREAMBOARD_ADMIN_USERNAME=admin
STREAMBOARD_ADMIN_PASSWORD=admin123
```

### Frontend (`frontend/.env`)

```
VITE_API_URL=http://localhost:8000
```

---

## Webhook Ingestion

### Example: Vendor A

```sh
curl -X POST http://localhost:8000/v1/webhooks/event \
  -H "X-API-KEY: changeme" \
  -H "Content-Type: application/json" \
  -d '{"id":"evt-123","ts":1690000000,"type":"payment","data":{"lease":"L-1","amount":1000}}'
```

### Example: Vendor B

```sh
curl -X POST http://localhost:8000/v1/webhooks/event \
  -H "X-API-KEY: changeme" \
  -H "Content-Type: application/json" \
  -d '{"event_id":"abc","timestamp":"2024-01-01T12:00:00Z","event_type":"lease_created","payload":{}}'
```

---

## WebSocket API

- **Endpoint:** `ws://localhost:8000/v1/ws/stream`
- **Auth:** Pass JWT in `Authorization: Bearer ...` header or `?api_key=...` query param.
- **On connect:** Receives recent events and metrics.
- **Live updates:** Receives new events and KPI metrics as they arrive.

---

## Exports

- **CSV:** `/v1/reports/export?format=csv&start=...&end=...`
- **XLSX:** `/v1/reports/export?format=xlsx&start=...&end=...` (async, check status at `/v1/reports/export/status/{id}`)

---

## Alert Rules

- **Create/Update:** `POST /v1/alerts/rules`
- **List triggered:** `GET /v1/alerts`

---

## Makefile Tasks

- `make up` — Start all services
- `make down` — Stop all services
- `make migrate` — Apply DB migrations
- `make seed` — Seed sample data
- `make test` — Run all tests
- `make lint` — Lint backend and frontend
- `make build` — Build production images
- `make worker` — Start Celery worker

---

## Production

- Use Docker Compose with production overrides or deploy containers behind a reverse proxy (e.g., Traefik, Nginx).
- Use managed PostgreSQL/Redis if desired.
- Set all secrets and DB URLs via environment variables.

## Prometheus Metrics

- `/metrics` endpoint exposes counters (events_ingested_total, ws_connections_total).
- For full Prometheus integration, see comments in `main.py`.

---

## Development Notes

- If Redis is unavailable, backend falls back to in-process pubsub for local dev.
- For test DB, SQLite is used as fallback (with a warning).
- All code is formatted and linted (black, isort, ruff, eslint, prettier).

---

## Contributing

PRs and issues welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

MIT

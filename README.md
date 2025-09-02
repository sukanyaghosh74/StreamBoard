# StreamBoard

StreamBoard is a polished, lightweight real-time dashboard for ingesting, normalizing, and visualizing live event streams (webhooks, Kafka, Redis Pub/Sub) and time-series KPIs for property and rent management. Designed to work alongside RentFlow/EventFlow while remaining a fully standalone, open-source solution.

---

## Features

* Real-time event ingestion via webhooks, batch, or CSV
* Live dashboard with event stream, KPI cards, time-series charts, and lease/payment tables
* Filtering, drill-down, and detail panels for events and leases
* Export functionality: streaming CSV and on-demand XLSX
* Simple alerting with rule management and triggered alert listing
* WebSocket support for live updates, using Redis Pub/Sub or fallback in-process pub/sub
* JWT authentication for UI and API-key support for webhooks
* Health and metrics endpoints for observability

---

## Architecture

* **Backend**: FastAPI, SQLAlchemy, Alembic, Uvicorn, Celery, Redis, PostgreSQL
* **Frontend**: React, TypeScript, Vite, Recharts
* **Worker**: Celery + Redis for scheduled aggregates, alerts, and exports
* **Exports**: Built with pandas, openpyxl, StreamingResponse
* **DevOps**: Docker Compose, Makefile, GitHub Actions for CI (lint, test, build)

---

## Quickstart Guide

1. **Clone and configure**

   ```bash
   git clone https://github.com/sukanyaghosh74/StreamBoard.git
   cd StreamBoard
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```
2. **Build and run services**

   ```bash
   docker compose up --build
   # or
   make up
   ```

   * Backend: `http://localhost:8000`
   * Frontend: `http://localhost:5173`
3. **Apply migrations and seed data**

   ```bash
   make migrate
   make seed
   ```
4. **Start the worker**

   ```bash
   make worker
   ```
5. **Run tests**

   ```bash
   make test
   ```

   Follow similarly for `make lint`, `make build`, etc.

---

## Webhook Ingestion Examples

**Vendor A**

```bash
curl -X POST http://localhost:8000/v1/webhooks/event \
  -H "X-API-KEY: changeme" \
  -H "Content-Type: application/json" \
  -d '{"id":"evt-123","ts":1690000000,"type":"payment","data":{"lease":"L-1","amount":1000}}'
```

**Vendor B**

```bash
curl -X POST http://localhost:8000/v1/webhooks/event \
  -H "X-API-KEY: changeme" \
  -H "Content-Type: application/json" \
  -d '{"event_id":"abc","timestamp":"2024-01-01T12:00:00Z","event_type":"lease_created","payload":{}}'
```

---

## WebSocket API

* **Endpoint**: `ws://localhost:8000/v1/ws/stream`
* **Auth**: JWT via `Authorization: Bearer ...` header or `?api_key=...` query param
* **Behavior**: On connect, receives recent events and metrics; live streaming continues thereafter

---

## Exports & Alerts

* **Exports**

  * CSV: `/v1/reports/export?format=csv&start=...&end=...`
  * XLSX: `/v1/reports/export?format=xlsx&start=...&end=...` (async; check status at `/v1/reports/export/status/{id}`)

* **Alerts**

  * Create/update rules: `POST /v1/alerts/rules`
  * List triggered alerts: `GET /v1/alerts`

---

## Makefile Tasks

| Task           | Description               |
| -------------- | ------------------------- |
| `make up`      | Start all services        |
| `make down`    | Stop all services         |
| `make migrate` | Apply database migrations |
| `make seed`    | Seed sample data          |
| `make test`    | Run all tests             |
| `make lint`    | Lint backend and frontend |
| `make build`   | Build production images   |
| `make worker`  | Start Celery worker       |

---

## Production Deployment

Use Docker Compose with production overrides or deploy containers behind a reverse proxy such as Traefik or Nginx. Use managed PostgreSQL/Redis if desired, and set secrets/DB URLs via environment variables.

---

## Observability: Prometheus Metrics

* Metrics endpoint: `/metrics` (exposes counters like `events_ingested_total`, `ws_connections_total`)
* Prometheus integration possible—see comments in `main.py` for guidance

---

## Development Notes

* If Redis is unavailable, backend falls back to in-process pub/sub for local development
* SQLite test DB used as fallback (with warning)
* Code is formatted and linted using `black`, `isort`, `ruff`, `eslint`, and `prettier`

---

## Contributing & License

PRs and issues are welcome! See `CONTRIBUTING.md` for guidelines.
Licensed under the **MIT License**.

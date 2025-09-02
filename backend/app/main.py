import logging
import sys
import uvicorn
from fastapi import FastAPI, Request, status, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import RedirectResponse
from app.core.config import settings
from app.api.v1 import webhooks, events, leases, reports, alerts, auth
from app.db.session import async_session
from app.services.publishing import get_pubsub_backend
import asyncio

# Structured JSON logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s %(message)s',
    stream=sys.stdout,
)

app = FastAPI(
    title="StreamBoard API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/v1/auth", tags=["auth"])
app.include_router(webhooks.router, prefix="/v1/webhooks", tags=["webhooks"])
app.include_router(events.router, prefix="/v1/events", tags=["events"])
app.include_router(leases.router, prefix="/v1/leases", tags=["leases"])
app.include_router(reports.router, prefix="/v1/reports", tags=["reports"])
app.include_router(alerts.router, prefix="/v1/alerts", tags=["alerts"])

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")

@app.get("/health", tags=["infra"])
async def health():
    return {"status": "ok"}

@app.get("/metrics", tags=["infra"])
async def metrics():
    # Placeholder for Prometheus metrics exposition
    # For full integration, use prometheus_fastapi_instrumentator
    return {
        "events_ingested_total": 0,
        "ws_connections_total": 0,
    }

@app.on_event("startup")
async def on_startup():
    # Test DB connection
    try:
        async with async_session() as session:
            await session.execute("SELECT 1")
        logging.info("DB connection OK")
    except Exception as e:
        logging.error(f"DB connection failed: {e}")
    # Test Redis connection (if available)
    pubsub = await get_pubsub_backend()
    await pubsub.test_connection()

@app.on_event("shutdown")
async def on_shutdown():
    pubsub = await get_pubsub_backend()
    await pubsub.close()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

from fastapi import APIRouter, Request, Header, status, Depends
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.services.normalize import normalize_event
from app.db.session import async_session
from app.db.models import Event
from app.services.publishing import publish_event
from sqlalchemy.exc import IntegrityError
from sqlalchemy import insert
import datetime

router = APIRouter()

@router.post("/event", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(
    request: Request,
    x_api_key: str = Header(..., alias="X-API-KEY"),
):
    if x_api_key != settings.webhook_api_key:
        return JSONResponse(status_code=401, content={"detail": "Invalid API key"})
    data = await request.json()
    normalized = normalize_event(data)
    if not normalized:
        return JSONResponse(status_code=400, content={"detail": "Unrecognized event shape"})
    async with async_session() as session:
        stmt = insert(Event).values(**normalized).on_conflict_do_nothing(
            index_elements=["source", "vendor_event_id"]
        )
        try:
            result = await session.execute(stmt)
            await session.commit()
            if result.rowcount:
                await publish_event(normalized)
            return {"event_id": normalized["vendor_event_id"]}
        except IntegrityError:
            await session.rollback()
            return JSONResponse(status_code=409, content={"detail": "Duplicate event"})

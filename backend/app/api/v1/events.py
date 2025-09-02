from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status
from fastapi.responses import JSONResponse
from sqlalchemy.future import select
from sqlalchemy import and_
from app.db.session import async_session
from app.db.models import Event
from app.schemas.event import EventOut
from app.core.security import get_current_user_ws, get_current_user
from app.services.publishing import subscribe_events
from typing import List, Optional
import datetime

router = APIRouter()

@router.get("/", response_model=List[EventOut])
async def list_events(
    start: Optional[datetime.datetime] = Query(None),
    end: Optional[datetime.datetime] = Query(None),
    type: Optional[str] = Query(None),
    property_id: Optional[int] = Query(None),
    tenant_id: Optional[int] = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    user=Depends(get_current_user),
):
    filters = []
    if start:
        filters.append(Event.event_time >= start)
    if end:
        filters.append(Event.event_time <= end)
    if type:
        filters.append(Event.type == type)
    if property_id:
        filters.append(Event.property_id == property_id)
    if tenant_id:
        filters.append(Event.tenant_id == tenant_id)
    async with async_session() as session:
        q = select(Event).where(and_(*filters)).order_by(Event.event_time.desc()).limit(limit).offset(offset)
        result = await session.execute(q)
        events = result.scalars().all()
        return [EventOut.from_orm(e) for e in events]

@router.post("/batch", status_code=202)
async def batch_events(
    request,
    user=Depends(get_current_user),
):
    # Accepts array of events or CSV upload
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
        # TODO: normalize and store each event
        return {"status": "accepted", "count": len(data)}
    elif "text/csv" in content_type:
        # TODO: parse CSV, normalize, store
        return {"status": "accepted", "count": 0}
    else:
        return JSONResponse(status_code=400, content={"detail": "Unsupported content type"})

@router.websocket("/ws/stream")
async def ws_stream(
    websocket: WebSocket,
    user=Depends(get_current_user_ws),
):
    await websocket.accept()
    try:
        async for message in subscribe_events():
            await websocket.send_json(message)
    except WebSocketDisconnect:
        pass

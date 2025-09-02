from fastapi import APIRouter, Depends, Query, Response
from app.core.security import get_current_user
from app.services.reports import get_kpis, get_time_series, stream_csv_export, start_xlsx_export, get_export_status
from typing import Optional
import datetime

router = APIRouter()

@router.get("/kpis")
async def kpis(
    start: Optional[datetime.datetime] = Query(None),
    end: Optional[datetime.datetime] = Query(None),
    user=Depends(get_current_user),
):
    return await get_kpis(start, end)

@router.get("/time_series")
async def time_series(
    metric: str = Query(..., regex="^(event_rate|revenue)$"),
    start: Optional[datetime.datetime] = Query(None),
    end: Optional[datetime.datetime] = Query(None),
    interval: str = Query("1h"),
    user=Depends(get_current_user),
):
    return await get_time_series(metric, start, end, interval)

@router.get("/export")
async def export_report(
    format: str = Query("csv", regex="^(csv|xlsx)$"),
    start: Optional[datetime.datetime] = Query(None),
    end: Optional[datetime.datetime] = Query(None),
    user=Depends(get_current_user),
):
    if format == "csv":
        return Response(
            content=stream_csv_export(start, end),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=events.csv"},
        )
    else:
        export_id = await start_xlsx_export(start, end)
        return {"export_id": export_id}

@router.get("/export/status/{export_id}")
async def export_status(export_id: str, user=Depends(get_current_user)):
    return await get_export_status(export_id)

from fastapi import APIRouter, Depends, Query
from sqlalchemy.future import select
from app.db.session import async_session
from app.db.models import Lease
from app.schemas.lease import LeaseOut
from app.core.security import get_current_user
from typing import List, Optional

router = APIRouter()

@router.get("/", response_model=List[LeaseOut])
async def list_leases(
    property_id: Optional[int] = Query(None),
    tenant_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    user=Depends(get_current_user),
):
    filters = []
    if property_id:
        filters.append(Lease.property_id == property_id)
    if tenant_id:
        filters.append(Lease.tenant_id == tenant_id)
    if status:
        filters.append(Lease.status == status)
    async with async_session() as session:
        q = select(Lease).where(*filters).limit(limit).offset(offset)
        result = await session.execute(q)
        leases = result.scalars().all()
        return [LeaseOut.from_orm(l) for l in leases]

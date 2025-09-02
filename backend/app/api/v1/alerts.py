from fastapi import APIRouter, Depends, status
from sqlalchemy.future import select
from app.db.session import async_session
from app.db.models import Alert, AlertRule
from app.schemas.alert import AlertRuleIn, AlertRuleOut, AlertOut
from app.core.security import get_current_user
from typing import List

router = APIRouter()

@router.post("/rules", response_model=AlertRuleOut)
async def create_or_update_rule(
    rule: AlertRuleIn,
    user=Depends(get_current_user),
):
    async with async_session() as session:
        db_rule = AlertRule(**rule.dict())
        session.add(db_rule)
        await session.commit()
        await session.refresh(db_rule)
        return AlertRuleOut.from_orm(db_rule)

@router.get("/", response_model=List[AlertOut])
async def list_alerts(user=Depends(get_current_user)):
    async with async_session() as session:
        q = select(Alert).order_by(Alert.triggered_at.desc()).limit(100)
        result = await session.execute(q)
        alerts = result.scalars().all()
        return [AlertOut.from_orm(a) for a in alerts]

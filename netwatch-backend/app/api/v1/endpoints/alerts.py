from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.constants import AlertStatus
from app.core.exceptions import NotFoundException
from app.core.permissions import require_permissions
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.alert import Alert, AlertRule
from app.models.user import User
from app.realtime.socket_manager import emit_org_event
from app.schemas.alert import AlertOut, AlertRuleCreate, AlertRuleOut

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertOut])
async def list_alerts(
    status: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("alerts:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Alert)
    if org_id:
        stmt = stmt.where(Alert.organization_id == org_id)
    if status:
        stmt = stmt.where(Alert.status == status)
    if severity:
        stmt = stmt.where(Alert.severity == severity)
    res = await db.execute(stmt.order_by(Alert.triggered_at.desc()))
    return res.scalars().all()


@router.post("/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(
    alert_id: str,
    current_user: User = Depends(require_permissions("alerts:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = res.scalar_one_or_none()
    if not alert:
        raise NotFoundException("Alert not found")
    resolve_org_scope(current_user, alert.organization_id)
    alert.status = AlertStatus.ACKNOWLEDGED.value
    alert.acknowledged_by = current_user.id
    alert.acknowledged_at = utc_now()
    await db.commit()
    await db.refresh(alert)
    return alert


@router.post("/{alert_id}/resolve", response_model=AlertOut)
async def resolve_alert(
    alert_id: str,
    current_user: User = Depends(require_permissions("alerts:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = res.scalar_one_or_none()
    if not alert:
        raise NotFoundException("Alert not found")
    resolve_org_scope(current_user, alert.organization_id)
    alert.status = AlertStatus.RESOLVED.value
    alert.resolved_at = utc_now()
    await db.commit()
    await db.refresh(alert)
    await emit_org_event(alert.organization_id, "alert.resolved", {"id": alert.id})
    return alert


@router.get("/rules", response_model=List[AlertRuleOut])
async def list_alert_rules(
    current_user: User = Depends(require_permissions("alerts:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(AlertRule)
    if org_id:
        stmt = stmt.where(AlertRule.organization_id == org_id)
    res = await db.execute(stmt.order_by(AlertRule.created_at.desc()))
    return res.scalars().all()


@router.post("/rules", response_model=AlertRuleOut)
async def create_alert_rule(
    payload: AlertRuleCreate,
    current_user: User = Depends(require_permissions("alerts:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    rule = AlertRule(organization_id=org_id, **payload.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule

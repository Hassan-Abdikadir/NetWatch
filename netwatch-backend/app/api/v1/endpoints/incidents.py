import random
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import resolve_org_scope
from app.core.constants import IncidentStatus
from app.core.exceptions import NotFoundException
from app.core.permissions import require_permissions
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.incident import Incident, IncidentAlert, IncidentTimeline
from app.models.user import User
from app.realtime.socket_manager import emit_org_event
from app.schemas.incident import IncidentCreate, IncidentNoteCreate, IncidentOut, IncidentUpdate

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("", response_model=List[IncidentOut])
async def list_incidents(
    status: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("incidents:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Incident).options(selectinload(Incident.timeline))
    if org_id:
        stmt = stmt.where(Incident.organization_id == org_id)
    if status:
        stmt = stmt.where(Incident.status == status)
    res = await db.execute(stmt.order_by(Incident.created_at.desc()))
    return res.scalars().all()


@router.post("", response_model=IncidentOut)
async def create_incident(
    payload: IncidentCreate,
    current_user: User = Depends(require_permissions("incidents:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    inc = Incident(
        organization_id=org_id,
        incident_number=f"INC-{random.randint(10000, 99999)}",
        title=payload.title,
        description=payload.description,
        severity=payload.severity,
        status=IncidentStatus.OPEN.value,
        assigned_to=payload.assigned_to,
        created_by=current_user.id,
    )
    db.add(inc)
    await db.flush()

    for aid in payload.alert_ids:
        db.add(IncidentAlert(incident_id=inc.id, alert_id=aid))

    db.add(
        IncidentTimeline(
            incident_id=inc.id,
            user_id=current_user.id,
            action_type="created",
            note=f"Incident created by {current_user.full_name}",
        )
    )
    await db.commit()
    await db.refresh(inc, ["timeline"])
    await emit_org_event(org_id, "incident.created", {"id": inc.id, "incident_number": inc.incident_number, "title": inc.title})
    return inc


@router.patch("/{incident_id}", response_model=IncidentOut)
async def update_incident(
    incident_id: str,
    payload: IncidentUpdate,
    current_user: User = Depends(require_permissions("incidents:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Incident).options(selectinload(Incident.timeline)).where(Incident.id == incident_id)
    )
    inc = res.scalar_one_or_none()
    if not inc:
        raise NotFoundException("Incident not found")
    resolve_org_scope(current_user, inc.organization_id)

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(inc, k, v)
    if payload.status == IncidentStatus.RESOLVED.value and not inc.resolved_at:
        inc.resolved_at = utc_now()
    if payload.status == IncidentStatus.CLOSED.value and not inc.closed_at:
        inc.closed_at = utc_now()

    db.add(
        IncidentTimeline(
            incident_id=inc.id,
            user_id=current_user.id,
            action_type="updated",
            note=f"Incident updated (status: {inc.status})",
        )
    )
    await db.commit()
    await db.refresh(inc, ["timeline"])
    await emit_org_event(inc.organization_id, "incident.updated", {"id": inc.id, "status": inc.status})
    return inc


@router.post("/{incident_id}/notes", response_model=IncidentOut)
async def add_incident_note(
    incident_id: str,
    payload: IncidentNoteCreate,
    current_user: User = Depends(require_permissions("incidents:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Incident).options(selectinload(Incident.timeline)).where(Incident.id == incident_id)
    )
    inc = res.scalar_one_or_none()
    if not inc:
        raise NotFoundException("Incident not found")
    resolve_org_scope(current_user, inc.organization_id)
    db.add(
        IncidentTimeline(
            incident_id=inc.id,
            user_id=current_user.id,
            action_type=payload.action_type,
            note=payload.note,
        )
    )
    await db.commit()
    await db.refresh(inc, ["timeline"])
    return inc

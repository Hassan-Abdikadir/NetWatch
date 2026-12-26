from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.constants import AlertStatus, DeviceStatus, IncidentStatus
from app.core.permissions import require_permissions
from app.database.connection import get_db
from app.models.alert import Alert
from app.models.device import Device, DeviceInterface
from app.models.incident import Incident
from app.models.metric import DeviceMetric, InterfaceMetric
from app.models.organization import Branch, Organization
from app.models.user import User
from app.modules.monitoring.service import poll_device_and_evaluate

router = APIRouter(tags=["Monitoring & Dashboards"])


@router.get("/dashboard/overview")
async def get_dashboard_overview(
    organization_id: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("dashboard:view")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, organization_id)

    dev_stmt = select(Device).where(Device.deleted_at.is_(None))
    alert_stmt = select(Alert).where(Alert.status != AlertStatus.RESOLVED.value)
    inc_stmt = select(Incident).where(Incident.status.in_([IncidentStatus.OPEN.value, IncidentStatus.INVESTIGATING.value]))
    branch_stmt = select(func.count(Branch.id))

    if org_id:
        dev_stmt = dev_stmt.where(Device.organization_id == org_id)
        alert_stmt = alert_stmt.where(Alert.organization_id == org_id)
        inc_stmt = inc_stmt.where(Incident.organization_id == org_id)
        branch_stmt = branch_stmt.where(Branch.organization_id == org_id)

    devices = (await db.execute(dev_stmt)).scalars().all()
    alerts = (await db.execute(alert_stmt.order_by(Alert.triggered_at.desc()).limit(10))).scalars().all()
    incidents = (await db.execute(inc_stmt.order_by(Incident.created_at.desc()).limit(5))).scalars().all()
    branch_count = (await db.execute(branch_stmt)).scalar() or 0
    org_count = (await db.execute(select(func.count(Organization.id)))).scalar() or 0

    total = len(devices)
    online = sum(1 for d in devices if d.status == DeviceStatus.ONLINE.value)
    warning = sum(1 for d in devices if d.status == DeviceStatus.WARNING.value)
    critical = sum(1 for d in devices if d.status == DeviceStatus.CRITICAL.value)
    offline = sum(1 for d in devices if d.status == DeviceStatus.OFFLINE.value)

    avg_cpu = round(sum(d.latest_cpu or 0 for d in devices) / total, 1) if total else 0.0
    avg_mem = round(sum(d.latest_memory or 0 for d in devices) / total, 1) if total else 0.0
    avg_latency = round(sum(d.latest_latency_ms or 0 for d in devices) / total, 2) if total else 0.0
    health_score = round(((online + warning * 0.5) / total) * 100, 1) if total else 100.0

    return {
        "kpis": {
            "total_devices": total,
            "online_devices": online,
            "warning_devices": warning,
            "critical_devices": critical,
            "offline_devices": offline,
            "active_alerts": len(alerts),
            "open_incidents": len(incidents),
            "branches": branch_count,
            "organizations": org_count,
            "health_score": health_score,
            "avg_cpu": avg_cpu,
            "avg_memory": avg_mem,
            "avg_latency_ms": avg_latency,
        },
        "recent_alerts": [
            {
                "id": a.id,
                "device_id": a.device_id,
                "severity": a.severity,
                "status": a.status,
                "title": a.title,
                "message": a.message,
                "triggered_at": a.triggered_at.isoformat(),
            }
            for a in alerts
        ],
        "recent_incidents": [
            {
                "id": i.id,
                "incident_number": i.incident_number,
                "title": i.title,
                "severity": i.severity,
                "status": i.status,
                "created_at": i.created_at.isoformat(),
            }
            for i in incidents
        ],
    }


@router.get("/monitoring/metrics")
async def get_monitoring_metrics(
    limit: int = Query(default=40, ge=1, le=200),
    current_user: User = Depends(require_permissions("monitoring:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(DeviceMetric)
    if org_id:
        stmt = stmt.where(DeviceMetric.organization_id == org_id)
    res = await db.execute(stmt.order_by(DeviceMetric.time.desc()).limit(limit))
    rows = list(reversed(res.scalars().all()))
    return [
        {
            "time": r.time.isoformat(),
            "device_id": r.device_id,
            "cpu_percent": r.cpu_percent,
            "memory_percent": r.memory_percent,
            "disk_percent": r.disk_percent,
            "latency_ms": r.latency_ms,
            "packet_loss_percent": r.packet_loss_percent,
            "status": r.status,
        }
        for r in rows
    ]


@router.post("/monitoring/poll-now")
async def trigger_poll_now(
    current_user: User = Depends(require_permissions("monitoring:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Device).where(Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    devices = (await db.execute(stmt)).scalars().all()
    for d in devices:
        await poll_device_and_evaluate(db, d)
    await db.commit()
    return {"polled_devices": len(devices)}


@router.get("/servers")
async def list_servers(
    current_user: User = Depends(require_permissions("servers:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Device).where(Device.device_type == "server", Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    res = await db.execute(stmt.order_by(Device.name))
    return res.scalars().all()


@router.get("/bandwidth")
async def get_bandwidth_summary(
    current_user: User = Depends(require_permissions("bandwidth:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    if_stmt = select(DeviceInterface)
    m_stmt = select(InterfaceMetric)
    if org_id:
        if_stmt = if_stmt.where(DeviceInterface.organization_id == org_id)
        m_stmt = m_stmt.where(InterfaceMetric.organization_id == org_id)

    interfaces = (await db.execute(if_stmt)).scalars().all()
    history = list(reversed((await db.execute(m_stmt.order_by(InterfaceMetric.time.desc()).limit(40))).scalars().all()))

    return {
        "interfaces": [
            {
                "id": i.id,
                "device_id": i.device_id,
                "name": i.name,
                "speed_mbps": i.speed_mbps,
                "oper_status": i.oper_status,
                "in_bps": i.in_bps,
                "out_bps": i.out_bps,
            }
            for i in interfaces
        ],
        "history": [
            {
                "time": h.time.isoformat(),
                "in_mbps": round(h.in_bps / 1_000_000, 2),
                "out_mbps": round(h.out_bps / 1_000_000, 2),
            }
            for h in history
        ],
    }

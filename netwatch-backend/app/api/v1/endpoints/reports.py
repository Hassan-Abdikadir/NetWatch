import csv
import io
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.permissions import require_permissions
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.audit_log import AuditLog
from app.models.device import Device
from app.models.metric import DeviceLog
from app.models.notification import Notification, Report, SystemSetting
from app.models.user import User
from app.modules.reports.pdf_generator import generate_devices_pdf

router = APIRouter(tags=["Logs, Analytics, Reports & Settings"])


class ReportCreate(BaseModel):
    name: str
    report_type: str = "uptime"
    format: str = "csv"


class SettingUpsert(BaseModel):
    key: str
    value: Dict[str, Any]


@router.get("/logs")
async def list_logs(
    severity: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(require_permissions("logs:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(DeviceLog)
    if org_id:
        stmt = stmt.where(DeviceLog.organization_id == org_id)
    if severity:
        stmt = stmt.where(DeviceLog.severity == severity)
    res = await db.execute(stmt.order_by(DeviceLog.time.desc()).limit(limit))
    return res.scalars().all()


@router.get("/analytics")
async def get_analytics(
    current_user: User = Depends(require_permissions("analytics:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Device).where(Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    devices = (await db.execute(stmt)).scalars().all()

    by_type: Dict[str, int] = {}
    by_status: Dict[str, int] = {}
    for d in devices:
        by_type[d.device_type] = by_type.get(d.device_type, 0) + 1
        by_status[d.status] = by_status.get(d.status, 0) + 1

    return {
        "device_distribution": [{"name": k, "value": v} for k, v in by_type.items()],
        "status_breakdown": [{"name": k, "value": v} for k, v in by_status.items()],
        "top_cpu_devices": [
            {"name": d.name, "cpu": d.latest_cpu or 0, "memory": d.latest_memory or 0}
            for d in sorted(devices, key=lambda x: x.latest_cpu or 0, reverse=True)[:6]
        ],
    }


@router.get("/reports")
async def list_reports(
    current_user: User = Depends(require_permissions("reports:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Report)
    if org_id:
        stmt = stmt.where(Report.organization_id == org_id)
    res = await db.execute(stmt.order_by(Report.created_at.desc()))
    return res.scalars().all()


@router.post("/reports")
async def create_report(
    payload: ReportCreate,
    current_user: User = Depends(require_permissions("reports:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    rep = Report(
        organization_id=org_id,
        created_by=current_user.id,
        name=payload.name,
        report_type=payload.report_type,
        format=payload.format,
        status="completed",
    )
    db.add(rep)
    await db.commit()
    await db.refresh(rep)
    return rep


@router.get("/reports/export/devices.csv")
async def export_devices_csv(
    current_user: User = Depends(require_permissions("reports:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Device).where(Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    devices = (await db.execute(stmt)).scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "IP Address", "Type", "Vendor", "Status", "CPU %", "Memory %", "Latency ms"])
    for d in devices:
        writer.writerow([d.name, d.ip_address, d.device_type, d.vendor or "", d.status, d.latest_cpu or 0, d.latest_memory or 0, d.latest_latency_ms or 0])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=netwatch-devices-report.csv"},
    )


@router.get("/reports/export/devices.pdf")
async def export_devices_pdf(
    current_user: User = Depends(require_permissions("reports:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(Device).where(Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    devices = (await db.execute(stmt)).scalars().all()
    org_name = current_user.organization.name if current_user.organization else "NetWatch Enterprise"
    pdf_bytes = generate_devices_pdf(devices, org_name=org_name)
    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=netwatch-devices-report.pdf"},
    )


@router.get("/audit-logs")
async def list_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(require_permissions("audit:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(AuditLog)
    if org_id:
        stmt = stmt.where(AuditLog.organization_id == org_id)
    res = await db.execute(stmt.order_by(AuditLog.created_at.desc()).limit(limit))
    return res.scalars().all()


@router.get("/notifications")
async def list_notifications(
    current_user: User = Depends(require_permissions("dashboard:view")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Notification)
        .where(Notification.organization_id == current_user.organization_id)
        .order_by(Notification.sent_at.desc())
        .limit(30)
    )
    return res.scalars().all()


@router.post("/notifications/{notif_id}/read")
async def mark_notification_read(
    notif_id: str,
    current_user: User = Depends(require_permissions("dashboard:view")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Notification).where(Notification.id == notif_id))
    notif = res.scalar_one_or_none()
    if notif:
        notif.is_read = True
        notif.read_at = utc_now()
        await db.commit()
    return {"ok": True}


@router.get("/settings")
async def get_settings_list(
    current_user: User = Depends(require_permissions("settings:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    res = await db.execute(select(SystemSetting).where(SystemSetting.organization_id == org_id))
    return res.scalars().all()


@router.put("/settings")
async def upsert_setting(
    payload: SettingUpsert,
    current_user: User = Depends(require_permissions("settings:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    res = await db.execute(
        select(SystemSetting).where(
            SystemSetting.organization_id == org_id, SystemSetting.key == payload.key
        )
    )
    setting = res.scalar_one_or_none()
    if setting:
        setting.value = payload.value
        setting.updated_by = current_user.id
    else:
        setting = SystemSetting(
            organization_id=org_id,
            key=payload.key,
            value=payload.value,
            updated_by=current_user.id,
        )
        db.add(setting)
    await db.commit()
    await db.refresh(setting)
    return setting

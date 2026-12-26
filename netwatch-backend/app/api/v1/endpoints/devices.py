from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import resolve_org_scope
from app.core.constants import DeviceStatus
from app.core.exceptions import ConflictException, NotFoundException
from app.core.permissions import require_permissions
from app.core.security import encrypt_credentials
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.device import Device, DeviceCredential, DeviceInterface
from app.models.metric import DeviceMetric
from app.models.user import User
from app.modules.audit.service import record_audit_log
from app.realtime.socket_manager import emit_org_event
from app.schemas.common import MessageResponse
from app.schemas.device import DeviceCreate, DeviceOut, DeviceUpdate

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=List[DeviceOut])
async def list_devices(
    organization_id: Optional[str] = Query(default=None),
    device_type: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("devices:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, organization_id)
    stmt = select(Device).options(selectinload(Device.interfaces)).where(Device.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(Device.organization_id == org_id)
    if device_type:
        stmt = stmt.where(Device.device_type == device_type)
    if status:
        stmt = stmt.where(Device.status == status)
    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            (Device.name.ilike(like)) | (Device.ip_address.ilike(like)) | (Device.hostname.ilike(like))
        )
    res = await db.execute(stmt.order_by(Device.created_at.desc()))
    return res.scalars().all()


@router.post("", response_model=DeviceOut)
async def create_device(
    payload: DeviceCreate,
    current_user: User = Depends(require_permissions("devices:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, payload.organization_id)
    dup = await db.execute(
        select(Device).where(
            Device.organization_id == org_id,
            Device.ip_address == payload.ip_address,
            Device.deleted_at.is_(None),
        )
    )
    if dup.scalar_one_or_none():
        raise ConflictException(f"Device with IP {payload.ip_address} already exists")

    device = Device(
        organization_id=org_id,
        branch_id=payload.branch_id,
        name=payload.name,
        hostname=payload.hostname,
        ip_address=payload.ip_address,
        mac_address=payload.mac_address,
        device_type=payload.device_type,
        vendor=payload.vendor,
        model=payload.model,
        os_version=payload.os_version,
        snmp_version=payload.snmp_version,
        polling_interval_sec=payload.polling_interval_sec,
        status=DeviceStatus.ONLINE.value,
        last_seen_at=utc_now(),
        extra_metadata=payload.metadata,
    )
    db.add(device)
    await db.flush()

    if payload.credentials:
        cred = DeviceCredential(
            device_id=device.id,
            organization_id=org_id,
            credential_type=payload.credentials.get("type", "snmp_v2c"),
            encrypted_payload=encrypt_credentials(payload.credentials),
        )
        db.add(cred)

    # Default interface
    db.add(
        DeviceInterface(
            device_id=device.id,
            organization_id=org_id,
            if_index=1,
            name="eth0",
            description="Primary Uplink",
            ip_address=payload.ip_address,
            speed_mbps=1000,
        )
    )

    await record_audit_log(
        db,
        action="device.created",
        resource_type="device",
        resource_id=device.id,
        user_id=current_user.id,
        organization_id=org_id,
        changes={"name": device.name, "ip_address": device.ip_address},
    )
    await db.commit()
    await db.refresh(device, ["interfaces"])
    await emit_org_event(org_id, "device.status.changed", {"device_id": device.id, "status": device.status})
    return device


@router.get("/{device_id}", response_model=DeviceOut)
async def get_device(
    device_id: str,
    current_user: User = Depends(require_permissions("devices:read")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Device)
        .options(selectinload(Device.interfaces))
        .where(Device.id == device_id, Device.deleted_at.is_(None))
    )
    device = res.scalar_one_or_none()
    if not device:
        raise NotFoundException("Device not found")
    resolve_org_scope(current_user, device.organization_id)
    return device


@router.get("/{device_id}/metrics")
async def get_device_metrics(
    device_id: str,
    limit: int = Query(default=30, ge=1, le=500),
    current_user: User = Depends(require_permissions("monitoring:read")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Device).where(Device.id == device_id, Device.deleted_at.is_(None)))
    device = res.scalar_one_or_none()
    if not device:
        raise NotFoundException("Device not found")
    resolve_org_scope(current_user, device.organization_id)

    m_res = await db.execute(
        select(DeviceMetric)
        .where(DeviceMetric.device_id == device_id)
        .order_by(DeviceMetric.time.desc())
        .limit(limit)
    )
    rows = list(reversed(m_res.scalars().all()))
    return [
        {
            "time": r.time.isoformat(),
            "cpu_percent": r.cpu_percent,
            "memory_percent": r.memory_percent,
            "disk_percent": r.disk_percent,
            "latency_ms": r.latency_ms,
            "packet_loss_percent": r.packet_loss_percent,
            "status": r.status,
        }
        for r in rows
    ]


@router.patch("/{device_id}", response_model=DeviceOut)
async def update_device(
    device_id: str,
    payload: DeviceUpdate,
    current_user: User = Depends(require_permissions("devices:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Device).options(selectinload(Device.interfaces)).where(Device.id == device_id, Device.deleted_at.is_(None))
    )
    device = res.scalar_one_or_none()
    if not device:
        raise NotFoundException("Device not found")
    resolve_org_scope(current_user, device.organization_id)
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(device, k, v)
    await db.commit()
    await db.refresh(device, ["interfaces"])
    return device


@router.delete("/{device_id}", response_model=MessageResponse)
async def delete_device(
    device_id: str,
    current_user: User = Depends(require_permissions("devices:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Device).where(Device.id == device_id, Device.deleted_at.is_(None)))
    device = res.scalar_one_or_none()
    if not device:
        raise NotFoundException("Device not found")
    resolve_org_scope(current_user, device.organization_id)
    device.deleted_at = utc_now()
    await db.commit()
    return MessageResponse(message="Device deleted")

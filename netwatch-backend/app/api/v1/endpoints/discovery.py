import ipaddress
import random
from typing import Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.constants import ApprovalStatus, ScanStatus
from app.core.exceptions import BadRequestException, NotFoundException
from app.core.permissions import require_permissions
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.device import Device
from app.models.discovery import DiscoveredDevice, DiscoveryRange, DiscoveryScan
from app.models.user import User
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/discovery", tags=["Network Discovery"])


class RangeCreate(BaseModel):
    name: str
    cidr: str
    scan_interval_min: int = 60
    branch_id: Optional[str] = None


class ScanTrigger(BaseModel):
    cidr: str
    range_id: Optional[str] = None


@router.get("/ranges")
async def list_ranges(
    current_user: User = Depends(require_permissions("discovery:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    res = await db.execute(select(DiscoveryRange).where(DiscoveryRange.organization_id == org_id))
    return res.scalars().all()


@router.post("/ranges")
async def create_range(
    payload: RangeCreate,
    current_user: User = Depends(require_permissions("discovery:write")),
    db: AsyncSession = Depends(get_db),
):
    try:
        ipaddress.ip_network(payload.cidr, strict=False)
    except ValueError:
        raise BadRequestException("Invalid CIDR notation")
    org_id = resolve_org_scope(current_user)
    rng = DiscoveryRange(
        organization_id=org_id,
        branch_id=payload.branch_id,
        name=payload.name,
        cidr=payload.cidr,
        scan_interval_min=payload.scan_interval_min,
        created_by=current_user.id,
    )
    db.add(rng)
    await db.commit()
    await db.refresh(rng)
    return rng


@router.get("/scans")
async def list_scans(
    current_user: User = Depends(require_permissions("discovery:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    res = await db.execute(
        select(DiscoveryScan)
        .where(DiscoveryScan.organization_id == org_id)
        .order_by(DiscoveryScan.started_at.desc())
    )
    return res.scalars().all()


@router.post("/scans")
async def trigger_scan(
    payload: ScanTrigger,
    current_user: User = Depends(require_permissions("discovery:write")),
    db: AsyncSession = Depends(get_db),
):
    try:
        net = ipaddress.ip_network(payload.cidr, strict=False)
    except ValueError:
        raise BadRequestException("Invalid CIDR notation")

    org_id = resolve_org_scope(current_user)
    scan = DiscoveryScan(
        organization_id=org_id,
        range_id=payload.range_id,
        cidr=payload.cidr,
        status=ScanStatus.RUNNING.value,
        triggered_by=current_user.id,
    )
    db.add(scan)
    await db.flush()

    # Safe non-destructive discovery simulation for authorized subnet hosts
    hosts = list(net.hosts())[:4]
    sample_types = [("Cisco", "router"), ("Ubiquiti", "switch"), ("Fortinet", "firewall"), ("Dell", "server")]
    found = 0
    for idx, ip in enumerate(hosts):
        vendor, dtype = sample_types[idx % len(sample_types)]
        disc = DiscoveredDevice(
            scan_id=scan.id,
            organization_id=org_id,
            ip_address=str(ip),
            mac_address=f"00:1A:2B:3C:{10+idx:02X}:{random.randint(10, 99):02X}",
            hostname=f"{dtype}-{str(ip).split('.')[-1]}.netwatch.local",
            vendor=vendor,
            detected_type=dtype,
            snmp_reachable=(idx % 2 == 0),
            approval_status=ApprovalStatus.PENDING.value,
        )
        db.add(disc)
        found += 1

    scan.hosts_found = found
    scan.status = ScanStatus.COMPLETED.value
    scan.completed_at = utc_now()
    await db.commit()
    await db.refresh(scan)
    return scan


@router.get("/discovered")
async def list_discovered(
    status: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("discovery:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    stmt = select(DiscoveredDevice).where(DiscoveredDevice.organization_id == org_id)
    if status:
        stmt = stmt.where(DiscoveredDevice.approval_status == status)
    res = await db.execute(stmt.order_by(DiscoveredDevice.discovered_at.desc()))
    return res.scalars().all()


@router.post("/discovered/{discovered_id}/approve", response_model=MessageResponse)
async def approve_discovered(
    discovered_id: str,
    current_user: User = Depends(require_permissions("discovery:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(DiscoveredDevice).where(DiscoveredDevice.id == discovered_id))
    disc = res.scalar_one_or_none()
    if not disc:
        raise NotFoundException("Discovered device not found")
    resolve_org_scope(current_user, disc.organization_id)

    device = Device(
        organization_id=disc.organization_id,
        name=disc.hostname or f"Device-{disc.ip_address}",
        hostname=disc.hostname,
        ip_address=disc.ip_address,
        mac_address=disc.mac_address,
        device_type=disc.detected_type,
        vendor=disc.vendor,
        status="online",
        last_seen_at=utc_now(),
    )
    db.add(device)
    await db.flush()
    disc.approval_status = ApprovalStatus.APPROVED.value
    disc.approved_device_id = device.id
    await db.commit()
    return MessageResponse(message="Device approved and added to inventory", data={"device_id": device.id})

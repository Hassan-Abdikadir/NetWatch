from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.permissions import require_permissions
from app.database.connection import get_db
from app.models.device import Device, TopologyLink
from app.models.user import User

router = APIRouter(prefix="/topology", tags=["Network Topology"])


class LinkCreate(BaseModel):
    source_device_id: str
    target_device_id: str
    link_type: str = "physical"
    bandwidth_mbps: int = 1000


@router.get("")
async def get_topology(
    current_user: User = Depends(require_permissions("topology:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    dev_stmt = select(Device).where(Device.deleted_at.is_(None))
    link_stmt = select(TopologyLink)
    if org_id:
        dev_stmt = dev_stmt.where(Device.organization_id == org_id)
        link_stmt = link_stmt.where(TopologyLink.organization_id == org_id)

    devices = (await db.execute(dev_stmt)).scalars().all()
    links = (await db.execute(link_stmt)).scalars().all()

    nodes = []
    for idx, d in enumerate(devices):
        nodes.append(
            {
                "id": d.id,
                "type": "deviceNode",
                "position": {"x": 120 + (idx % 4) * 260, "y": 80 + (idx // 4) * 180},
                "data": {
                    "label": d.name,
                    "ip_address": d.ip_address,
                    "device_type": d.device_type,
                    "status": d.status,
                    "cpu": d.latest_cpu,
                    "latency_ms": d.latest_latency_ms,
                },
            }
        )

    edges = [
        {
            "id": l.id,
            "source": l.source_device_id,
            "target": l.target_device_id,
            "label": f"{l.bandwidth_mbps} Mbps",
            "animated": l.status == "active",
            "data": {"link_type": l.link_type, "status": l.status},
        }
        for l in links
    ]
    return {"nodes": nodes, "edges": edges}


@router.post("/links")
async def create_topology_link(
    payload: LinkCreate,
    current_user: User = Depends(require_permissions("topology:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user)
    link = TopologyLink(
        organization_id=org_id,
        source_device_id=payload.source_device_id,
        target_device_id=payload.target_device_id,
        link_type=payload.link_type,
        bandwidth_mbps=payload.bandwidth_mbps,
    )
    db.add(link)
    await db.commit()
    await db.refresh(link)
    return link

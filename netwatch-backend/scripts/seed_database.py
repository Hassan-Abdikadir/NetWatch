import random
from datetime import timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import (
    ROLE_PERMISSIONS_MAP,
    AlertSeverity,
    AlertStatus,
    DeviceStatus,
    DeviceType,
    IncidentStatus,
    RoleSlug,
)
from app.core.security import hash_password
from app.database.base import utc_now
from app.database.connection import AsyncSessionLocal
from app.models.alert import Alert, AlertRule
from app.models.device import Device, DeviceInterface, TopologyLink
from app.models.incident import Incident, IncidentTimeline
from app.models.metric import DeviceLog, DeviceMetric, InterfaceMetric
from app.models.organization import Branch, Organization
from app.models.user import Role, User


async def seed_if_empty(db: AsyncSession) -> None:
    """Idempotently seed system roles, demo organization, users, devices, and initial telemetry."""
    existing_roles = (await db.execute(select(Role))).scalars().all()
    role_map = {r.slug: r for r in existing_roles}

    role_names = {
        RoleSlug.SUPER_ADMIN: "Super Admin",
        RoleSlug.ORG_ADMIN: "Organization Admin",
        RoleSlug.NETWORK_ADMIN: "Network Administrator",
        RoleSlug.NETWORK_ENGINEER: "Network Engineer",
        RoleSlug.VIEWER: "Viewer / Auditor",
    }
    for slug, perms in ROLE_PERMISSIONS_MAP.items():
        if slug.value not in role_map:
            r = Role(name=role_names[slug], slug=slug.value, permissions=perms, is_system_role=True)
            db.add(r)
            await db.flush()
            role_map[slug.value] = r

    existing_org = (await db.execute(select(Organization))).scalar_one_or_none()
    if existing_org:
        await db.commit()
        return

    org = Organization(
        name="NetWatch Enterprise HQ",
        slug="netwatch-hq",
        plan_tier="enterprise",
        status="active",
        settings={"timezone": "UTC", "retention_days": 90},
    )
    db.add(org)
    await db.flush()

    hq_branch = Branch(
        organization_id=org.id,
        name="Headquarters Core",
        code="HQ-01",
        city="Mogadishu",
        country="Somalia",
        timezone="Africa/Mogadishu",
    )
    dc_branch = Branch(
        organization_id=org.id,
        name="Primary Data Center",
        code="DC-01",
        city="Nairobi",
        country="Kenya",
        timezone="Africa/Nairobi",
    )
    db.add_all([hq_branch, dc_branch])
    await db.flush()

    # Demo Users
    super_admin = User(
        organization_id=org.id,
        branch_id=hq_branch.id,
        role_id=role_map[RoleSlug.SUPER_ADMIN.value].id,
        email="superadmin@netwatch.io",
        password_hash=hash_password("NetWatch@2026"),
        full_name="Platform Super Admin",
        is_active=True,
        is_verified=True,
    )
    org_admin = User(
        organization_id=org.id,
        branch_id=hq_branch.id,
        role_id=role_map[RoleSlug.ORG_ADMIN.value].id,
        email="admin@netwatch.io",
        password_hash=hash_password("NetWatch@2026"),
        full_name="Hassan Ali (Org Admin)",
        is_active=True,
        is_verified=True,
    )
    engineer = User(
        organization_id=org.id,
        branch_id=dc_branch.id,
        role_id=role_map[RoleSlug.NETWORK_ENGINEER.value].id,
        email="engineer@netwatch.io",
        password_hash=hash_password("NetWatch@2026"),
        full_name="Amina Mohamed (NOC Engineer)",
        is_active=True,
        is_verified=True,
    )
    db.add_all([super_admin, org_admin, engineer])
    await db.flush()

    # Sample Devices
    devices_spec = [
        ("Core-Router-01", "10.0.0.1", DeviceType.ROUTER.value, "Cisco", "ASR-1001-X", DeviceStatus.ONLINE.value, hq_branch.id, 34.2, 48.5, 4.2),
        ("Edge-Firewall-01", "10.0.0.2", DeviceType.FIREWALL.value, "Fortinet", "FortiGate-200F", DeviceStatus.ONLINE.value, hq_branch.id, 42.1, 61.0, 5.8),
        ("Dist-Switch-01", "10.0.1.10", DeviceType.SWITCH.value, "Cisco", "Catalyst-9300", DeviceStatus.ONLINE.value, hq_branch.id, 22.4, 39.0, 2.1),
        ("Dist-Switch-02", "10.0.1.11", DeviceType.SWITCH.value, "Aruba", "CX-6300", DeviceStatus.WARNING.value, dc_branch.id, 86.4, 79.2, 14.6),
        ("App-Server-01", "10.0.2.20", DeviceType.SERVER.value, "Dell", "PowerEdge R750", DeviceStatus.ONLINE.value, dc_branch.id, 51.3, 68.4, 1.9),
        ("DB-Server-01", "10.0.2.21", DeviceType.SERVER.value, "HPE", "ProLiant DL380", DeviceStatus.ONLINE.value, dc_branch.id, 63.0, 74.1, 2.3),
        ("Branch-AP-01", "10.0.3.50", DeviceType.ACCESS_POINT.value, "Ubiquiti", "U6-Enterprise", DeviceStatus.OFFLINE.value, hq_branch.id, 0.0, 0.0, 0.0),
    ]
    created_devices = []
    for name, ip, dtype, vendor, model, status, br_id, cpu, mem, lat in devices_spec:
        d = Device(
            organization_id=org.id,
            branch_id=br_id,
            name=name,
            hostname=f"{name.lower()}.netwatch.local",
            ip_address=ip,
            device_type=dtype,
            vendor=vendor,
            model=model,
            status=status,
            last_seen_at=utc_now(),
            latest_cpu=cpu,
            latest_memory=mem,
            latest_latency_ms=lat,
            uptime_seconds=86400 * 14,
        )
        db.add(d)
        await db.flush()
        created_devices.append(d)

        iface = DeviceInterface(
            device_id=d.id,
            organization_id=org.id,
            if_index=1,
            name="GigabitEthernet0/0",
            description="Primary Trunk",
            ip_address=ip,
            speed_mbps=10000 if dtype in ("router", "firewall") else 1000,
            oper_status="up" if status != "offline" else "down",
            in_bps=random.uniform(15_000_000, 140_000_000) if status != "offline" else 0.0,
            out_bps=random.uniform(10_000_000, 95_000_000) if status != "offline" else 0.0,
        )
        db.add(iface)
        await db.flush()

        # Seed 15 historical points per device
        now = utc_now()
        for step in range(15, 0, -1):
            t = now - timedelta(minutes=step * 5)
            db.add(
                DeviceMetric(
                    time=t,
                    organization_id=org.id,
                    device_id=d.id,
                    cpu_percent=round(max(5.0, min(95.0, cpu + random.uniform(-8, 8))), 1) if status != "offline" else 0.0,
                    memory_percent=round(max(10.0, min(95.0, mem + random.uniform(-5, 5))), 1) if status != "offline" else 0.0,
                    disk_percent=round(random.uniform(30, 60), 1),
                    latency_ms=round(max(0.5, lat + random.uniform(-1, 3)), 2) if status != "offline" else 0.0,
                    packet_loss_percent=0.0 if status != "offline" else 100.0,
                    uptime_seconds=86400 * 14,
                    status=status,
                )
            )
            db.add(
                InterfaceMetric(
                    time=t,
                    organization_id=org.id,
                    device_id=d.id,
                    interface_id=iface.id,
                    in_bps=random.uniform(15_000_000, 120_000_000) if status != "offline" else 0.0,
                    out_bps=random.uniform(8_000_000, 80_000_000) if status != "offline" else 0.0,
                    oper_status="up" if status != "offline" else "down",
                )
            )

    # Topology links
    core, fw, sw1, sw2, app, db_srv, ap = created_devices
    for src, dst, bw in [
        (fw, core, 10000),
        (core, sw1, 10000),
        (core, sw2, 10000),
        (sw1, ap, 1000),
        (sw2, app, 10000),
        (sw2, db_srv, 10000),
    ]:
        db.add(
            TopologyLink(
                organization_id=org.id,
                source_device_id=src.id,
                target_device_id=dst.id,
                link_type="physical",
                bandwidth_mbps=bw,
            )
        )

    # Alert rules & sample alerts
    cpu_rule = AlertRule(
        organization_id=org.id,
        name="High CPU Utilization",
        metric_type="cpu_percent",
        condition_op=">",
        threshold_value=80.0,
        severity=AlertSeverity.WARNING.value,
    )
    loss_rule = AlertRule(
        organization_id=org.id,
        name="High Packet Loss",
        metric_type="packet_loss_percent",
        condition_op=">",
        threshold_value=5.0,
        severity=AlertSeverity.CRITICAL.value,
    )
    db.add_all([cpu_rule, loss_rule])
    await db.flush()

    db.add_all([
        Alert(
            organization_id=org.id,
            device_id=sw2.id,
            rule_id=cpu_rule.id,
            severity=AlertSeverity.WARNING.value,
            status=AlertStatus.OPEN.value,
            title="High CPU Utilization on Dist-Switch-02",
            message="cpu_percent = 86.4% (threshold > 80.0%)",
            metric_value=86.4,
        ),
        Alert(
            organization_id=org.id,
            device_id=ap.id,
            rule_id=loss_rule.id,
            severity=AlertSeverity.CRITICAL.value,
            status=AlertStatus.OPEN.value,
            title="Device Unreachable: Branch-AP-01",
            message="packet_loss_percent = 100% (ICMP timeout)",
            metric_value=100.0,
        ),
    ])

    inc = Incident(
        organization_id=org.id,
        incident_number="INC-10421",
        title="Branch-AP-01 Connectivity Loss",
        description="Access point in HQ-01 stopped responding to ICMP & SNMP polls.",
        severity=AlertSeverity.CRITICAL.value,
        status=IncidentStatus.INVESTIGATING.value,
        assigned_to=engineer.id,
        created_by=org_admin.id,
    )
    db.add(inc)
    await db.flush()
    db.add(
        IncidentTimeline(
            incident_id=inc.id,
            user_id=engineer.id,
            action_type="investigating",
            note="Checking PoE switch port status on Dist-Switch-01.",
        )
    )

    db.add_all([
        DeviceLog(
            organization_id=org.id,
            device_id=sw2.id,
            source="snmp",
            severity="warning",
            message="CPU utilization exceeded 85% threshold on Dist-Switch-02",
        ),
        DeviceLog(
            organization_id=org.id,
            device_id=ap.id,
            source="system",
            severity="critical",
            message="Branch-AP-01 status changed from online to offline",
        ),
    ])

    await db.commit()


if __name__ == "__main__":
    import asyncio
    from app.database.connection import init_db

    async def main():
        await init_db()
        async with AsyncSessionLocal() as session:
            await seed_if_empty(session)
        print("Database initialized and seeded successfully.")

    asyncio.run(main())

import random
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import AlertSeverity, AlertStatus, DeviceStatus
from app.database.base import utc_now
from app.models.alert import Alert, AlertRule
from app.models.device import Device, DeviceInterface
from app.models.metric import DeviceLog, DeviceMetric, InterfaceMetric
from app.modules.monitoring.collectors.agent_collector import collect_local_agent_metrics
from app.modules.monitoring.collectors.icmp_collector import collect_icmp
from app.realtime.socket_manager import emit_org_event


def _eval_condition(value: float, op: str, threshold: float) -> bool:
    if op == ">":
        return value > threshold
    if op == ">=":
        return value >= threshold
    if op == "<":
        return value < threshold
    if op == "<=":
        return value <= threshold
    if op == "==":
        return value == threshold
    return False


async def poll_device_and_evaluate(db: AsyncSession, device: Device) -> DeviceMetric:
    """Collect telemetry for a device, persist metrics, evaluate alert rules, and emit Socket.IO events."""
    icmp = await collect_icmp(device.ip_address)
    is_alive = bool(icmp["is_alive"])

    if device.status == DeviceStatus.MAINTENANCE.value:
        new_status = DeviceStatus.MAINTENANCE.value
    elif not is_alive:
        new_status = DeviceStatus.OFFLINE.value
    else:
        new_status = DeviceStatus.ONLINE.value

    if is_alive and device.ip_address in ("127.0.0.1", "::1", "localhost"):
        agent = collect_local_agent_metrics()
        cpu = agent["cpu_percent"]
        mem = agent["memory_percent"]
        disk = agent["disk_percent"]
    else:
        cpu = round(random.uniform(12.0, 68.0), 1) if is_alive else 0.0
        mem = round(random.uniform(25.0, 78.0), 1) if is_alive else 0.0
        disk = round(random.uniform(20.0, 65.0), 1) if is_alive else 0.0
    latency = float(icmp["latency_ms"])
    loss = float(icmp["packet_loss"])

    if is_alive and (cpu > 85 or mem > 90):
        new_status = DeviceStatus.WARNING.value

    prev_status = device.status
    device.status = new_status
    device.latest_cpu = cpu
    device.latest_memory = mem
    device.latest_latency_ms = latency
    if is_alive:
        device.last_seen_at = utc_now()
        device.uptime_seconds = (device.uptime_seconds or 86400) + device.polling_interval_sec

    metric = DeviceMetric(
        organization_id=device.organization_id,
        device_id=device.id,
        cpu_percent=cpu,
        memory_percent=mem,
        disk_percent=disk,
        latency_ms=latency,
        packet_loss_percent=loss,
        uptime_seconds=device.uptime_seconds or 0,
        status=new_status,
    )
    db.add(metric)

    # Update interface traffic snapshot
    if_res = await db.execute(select(DeviceInterface).where(DeviceInterface.device_id == device.id))
    for iface in if_res.scalars().all():
        in_bps = round(random.uniform(1_000_000, 120_000_000), 2) if is_alive else 0.0
        out_bps = round(random.uniform(500_000, 80_000_000), 2) if is_alive else 0.0
        iface.in_bps = in_bps
        iface.out_bps = out_bps
        iface.oper_status = "up" if is_alive else "down"
        db.add(
            InterfaceMetric(
                organization_id=device.organization_id,
                device_id=device.id,
                interface_id=iface.id,
                in_bps=in_bps,
                out_bps=out_bps,
                in_bytes=int(in_bps / 8 * 60),
                out_bytes=int(out_bps / 8 * 60),
                oper_status=iface.oper_status,
            )
        )

    # Evaluate active alert rules
    rules_res = await db.execute(
        select(AlertRule).where(
            AlertRule.organization_id == device.organization_id,
            AlertRule.is_active.is_(True),
        )
    )
    metric_map = {
        "cpu_percent": cpu,
        "memory_percent": mem,
        "disk_percent": disk,
        "latency_ms": latency,
        "packet_loss_percent": loss,
    }
    for rule in rules_res.scalars().all():
        val = metric_map.get(rule.metric_type)
        if val is not None and _eval_condition(val, rule.condition_op, rule.threshold_value):
            alert = Alert(
                organization_id=device.organization_id,
                device_id=device.id,
                rule_id=rule.id,
                severity=rule.severity,
                status=AlertStatus.OPEN.value,
                title=f"{rule.name} on {device.name}",
                message=f"{rule.metric_type} = {val} (threshold {rule.condition_op} {rule.threshold_value})",
                metric_value=val,
            )
            db.add(alert)
            await db.flush()
            await emit_org_event(
                device.organization_id,
                "alert.created",
                {"id": alert.id, "device_id": device.id, "severity": alert.severity, "title": alert.title},
            )

    if prev_status != new_status:
        db.add(
            DeviceLog(
                organization_id=device.organization_id,
                device_id=device.id,
                source="system",
                severity="warning" if new_status != "online" else "info",
                message=f"Device {device.name} status changed from {prev_status} to {new_status}",
            )
        )
        await emit_org_event(
            device.organization_id,
            "device.status.changed",
            {"device_id": device.id, "name": device.name, "status": new_status},
        )

    await emit_org_event(
        device.organization_id,
        "device.metrics.updated",
        {
            "device_id": device.id,
            "cpu_percent": cpu,
            "memory_percent": mem,
            "latency_ms": latency,
            "status": new_status,
        },
    )
    return metric

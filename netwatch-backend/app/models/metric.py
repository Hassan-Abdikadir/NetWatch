from datetime import datetime
from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, UUIDMixin, utc_now


class DeviceMetric(Base, UUIDMixin):
    """Time-series device metrics (TimescaleDB hypertable on `time` in production)."""

    __tablename__ = "device_metrics"

    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cpu_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    memory_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    disk_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    packet_loss_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    uptime_seconds: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="online", nullable=False)


class InterfaceMetric(Base, UUIDMixin):
    """Time-series interface bandwidth & traffic metrics."""

    __tablename__ = "interface_metrics"

    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    interface_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("device_interfaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    in_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    out_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    in_bps: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    out_bps: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    in_errors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    out_errors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    oper_status: Mapped[str] = mapped_column(String(20), default="up", nullable=False)


class ConnectivityCheck(Base, UUIDMixin):
    """ICMP / HTTP / DNS reachability checks."""

    __tablename__ = "connectivity_checks"

    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_name: Mapped[str] = mapped_column(String(200), nullable=False)
    target_address: Mapped[str] = mapped_column(String(255), nullable=False)
    check_type: Mapped[str] = mapped_column(String(20), default="icmp", nullable=False)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_up: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DeviceLog(Base, UUIDMixin):
    """Syslog, SNMP traps, SSH & system events."""

    __tablename__ = "device_logs"

    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="SET NULL"), nullable=True, index=True
    )
    source: Mapped[str] = mapped_column(String(40), default="system", nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="info", nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    raw_payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

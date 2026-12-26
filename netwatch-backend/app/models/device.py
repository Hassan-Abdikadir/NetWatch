from datetime import datetime
from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import DeviceStatus, DeviceType
from app.database.base import Base, TimestampMixin, UUIDMixin, utc_now


class Device(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "devices"

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    branch_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("branches.id", ondelete="SET NULL"), nullable=True, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    hostname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ip_address: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    mac_address: Mapped[str | None] = mapped_column(String(32), nullable=True)
    device_type: Mapped[str] = mapped_column(
        String(40), default=DeviceType.ROUTER.value, nullable=False, index=True
    )
    vendor: Mapped[str | None] = mapped_column(String(120), nullable=True)
    model: Mapped[str | None] = mapped_column(String(120), nullable=True)
    os_version: Mapped[str | None] = mapped_column(String(120), nullable=True)
    snmp_version: Mapped[str | None] = mapped_column(String(20), default="v2c", nullable=True)
    polling_interval_sec: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default=DeviceStatus.UNKNOWN.value, nullable=False, index=True
    )
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    latest_cpu: Mapped[float | None] = mapped_column(Float, nullable=True)
    latest_memory: Mapped[float | None] = mapped_column(Float, nullable=True)
    latest_latency_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    uptime_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    extra_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    organization = relationship("Organization", back_populates="devices")
    branch = relationship("Branch", back_populates="devices")
    interfaces = relationship("DeviceInterface", back_populates="device", cascade="all, delete-orphan")
    credentials = relationship("DeviceCredential", back_populates="device", cascade="all, delete-orphan")


class DeviceCredential(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "device_credentials"

    device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    credential_type: Mapped[str] = mapped_column(String(30), nullable=False)
    encrypted_payload: Mapped[str] = mapped_column(Text, nullable=False)

    device = relationship("Device", back_populates="credentials")


class DeviceInterface(Base, UUIDMixin):
    __tablename__ = "device_interfaces"

    device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True
    )
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    if_index: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    mac_address: Mapped[str | None] = mapped_column(String(32), nullable=True)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    speed_mbps: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    admin_status: Mapped[str] = mapped_column(String(20), default="up", nullable=False)
    oper_status: Mapped[str] = mapped_column(String(20), default="up", nullable=False)
    in_bps: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    out_bps: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    device = relationship("Device", back_populates="interfaces")


class TopologyLink(Base, UUIDMixin):
    __tablename__ = "topology_links"

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False
    )
    source_interface_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("device_interfaces.id", ondelete="SET NULL"), nullable=True
    )
    target_device_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False
    )
    target_interface_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("device_interfaces.id", ondelete="SET NULL"), nullable=True
    )
    link_type: Mapped[str] = mapped_column(String(30), default="physical", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="active", nullable=False)
    bandwidth_mbps: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    hostname: Optional[str] = None
    ip_address: str = Field(min_length=3, max_length=64)
    mac_address: Optional[str] = None
    device_type: str = "router"
    vendor: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    snmp_version: Optional[str] = "v2c"
    polling_interval_sec: int = Field(default=60, ge=10, le=3600)
    branch_id: Optional[str] = None
    organization_id: Optional[str] = None
    metadata: Dict[str, Any] = {}
    credentials: Optional[Dict[str, Any]] = None


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    hostname: Optional[str] = None
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    device_type: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    polling_interval_sec: Optional[int] = None
    status: Optional[str] = None
    branch_id: Optional[str] = None


class DeviceInterfaceOut(BaseModel):
    id: str
    if_index: int
    name: str
    description: Optional[str] = None
    mac_address: Optional[str] = None
    ip_address: Optional[str] = None
    speed_mbps: int
    admin_status: str
    oper_status: str
    in_bps: float
    out_bps: float

    model_config = {"from_attributes": True}


class DeviceOut(BaseModel):
    id: str
    organization_id: str
    branch_id: Optional[str] = None
    name: str
    hostname: Optional[str] = None
    ip_address: str
    mac_address: Optional[str] = None
    device_type: str
    vendor: Optional[str] = None
    model: Optional[str] = None
    os_version: Optional[str] = None
    snmp_version: Optional[str] = None
    polling_interval_sec: int
    status: str
    last_seen_at: Optional[datetime] = None
    latest_cpu: Optional[float] = None
    latest_memory: Optional[float] = None
    latest_latency_ms: Optional[float] = None
    uptime_seconds: Optional[int] = None
    created_at: datetime
    interfaces: List[DeviceInterfaceOut] = []

    model_config = {"from_attributes": True}

from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class AlertRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    metric_type: str
    condition_op: str = ">"
    threshold_value: float
    duration_sec: int = Field(default=60, ge=0)
    severity: str = "warning"
    target_filter: Dict[str, Any] = {}
    is_active: bool = True


class AlertRuleOut(BaseModel):
    id: str
    organization_id: str
    name: str
    metric_type: str
    condition_op: str
    threshold_value: float
    duration_sec: int
    severity: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: str
    organization_id: str
    device_id: str
    rule_id: Optional[str] = None
    severity: str
    status: str
    title: str
    message: str
    metric_value: Optional[float] = None
    triggered_at: datetime
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

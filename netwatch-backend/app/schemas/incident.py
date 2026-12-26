from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: Optional[str] = None
    severity: str = "critical"
    assigned_to: Optional[str] = None
    alert_ids: List[str] = []


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    root_cause: Optional[str] = None


class IncidentNoteCreate(BaseModel):
    note: str = Field(min_length=1)
    action_type: str = "comment"


class IncidentTimelineOut(BaseModel):
    id: str
    user_id: Optional[str] = None
    action_type: str
    note: str
    created_at: datetime

    model_config = {"from_attributes": True}


class IncidentOut(BaseModel):
    id: str
    organization_id: str
    incident_number: str
    title: str
    description: Optional[str] = None
    severity: str
    status: str
    assigned_to: Optional[str] = None
    root_cause: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    timeline: List[IncidentTimelineOut] = []

    model_config = {"from_attributes": True}

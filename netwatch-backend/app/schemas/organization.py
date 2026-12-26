from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    slug: str = Field(min_length=2, max_length=120)
    plan_tier: str = "enterprise"
    settings: Dict[str, Any] = {}


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    plan_tier: Optional[str] = None
    status: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


class OrganizationOut(BaseModel):
    id: str
    name: str
    slug: str
    plan_tier: str
    status: str
    settings: Dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class BranchCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    code: str = Field(min_length=1, max_length=50)
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    timezone: str = "UTC"
    organization_id: Optional[str] = None


class BranchOut(BaseModel):
    id: str
    organization_id: str
    name: str
    code: str
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    timezone: str
    created_at: datetime

    model_config = {"from_attributes": True}

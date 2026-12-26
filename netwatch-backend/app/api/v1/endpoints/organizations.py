from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import RoleSlug
from app.core.exceptions import ConflictException, NotFoundException
from app.core.permissions import require_permissions
from app.database.connection import get_db
from app.models.organization import Organization
from app.models.user import User
from app.schemas.organization import OrganizationCreate, OrganizationOut, OrganizationUpdate

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("", response_model=List[OrganizationOut])
async def list_organizations(
    current_user: User = Depends(require_permissions("organizations:read")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Organization)
    if current_user.role.slug != RoleSlug.SUPER_ADMIN.value:
        stmt = stmt.where(Organization.id == current_user.organization_id)
    res = await db.execute(stmt.order_by(Organization.created_at.desc()))
    return res.scalars().all()


@router.post("", response_model=OrganizationOut)
async def create_organization(
    payload: OrganizationCreate,
    current_user: User = Depends(require_permissions("organizations:write")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(Organization).where(Organization.slug == payload.slug))
    if existing.scalar_one_or_none():
        raise ConflictException("Organization slug already exists")
    org = Organization(**payload.model_dump())
    db.add(org)
    await db.commit()
    await db.refresh(org)
    return org


@router.get("/{org_id}", response_model=OrganizationOut)
async def get_organization(
    org_id: str,
    current_user: User = Depends(require_permissions("organizations:read")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = res.scalar_one_or_none()
    if not org:
        raise NotFoundException("Organization not found")
    return org


@router.patch("/{org_id}", response_model=OrganizationOut)
async def update_organization(
    org_id: str,
    payload: OrganizationUpdate,
    current_user: User = Depends(require_permissions("organizations:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Organization).where(Organization.id == org_id))
    org = res.scalar_one_or_none()
    if not org:
        raise NotFoundException("Organization not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(org, k, v)
    await db.commit()
    await db.refresh(org)
    return org

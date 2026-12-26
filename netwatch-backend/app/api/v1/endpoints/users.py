from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import resolve_org_scope
from app.core.exceptions import ConflictException, NotFoundException
from app.core.permissions import require_permissions
from app.core.security import hash_password
from app.database.base import utc_now
from app.database.connection import get_db
from app.models.user import Role, User
from app.modules.audit.service import record_audit_log
from app.schemas.auth import RoleOut, UserCreate, UserOut, UserUpdate
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/users", tags=["Users & Roles"])


@router.get("/roles", response_model=List[RoleOut])
async def list_roles(
    current_user: User = Depends(require_permissions("users:read")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Role).order_by(Role.name))
    return res.scalars().all()


@router.get("", response_model=List[UserOut])
async def list_users(
    organization_id: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("users:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, organization_id)
    stmt = select(User).options(selectinload(User.role)).where(User.deleted_at.is_(None))
    if org_id:
        stmt = stmt.where(User.organization_id == org_id)
    res = await db.execute(stmt.order_by(User.created_at.desc()))
    return res.scalars().all()


@router.post("", response_model=UserOut)
async def create_user(
    payload: UserCreate,
    current_user: User = Depends(require_permissions("users:write")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing.scalar_one_or_none():
        raise ConflictException("Email already exists")

    org_id = resolve_org_scope(current_user, payload.organization_id)
    user = User(
        organization_id=org_id,
        branch_id=payload.branch_id,
        role_id=payload.role_id,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.flush()
    await record_audit_log(
        db,
        action="user.created",
        resource_type="user",
        resource_id=user.id,
        user_id=current_user.id,
        organization_id=org_id,
    )
    await db.commit()
    await db.refresh(user, ["role"])
    return user


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    current_user: User = Depends(require_permissions("users:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(User).options(selectinload(User.role)).where(User.id == user_id, User.deleted_at.is_(None))
    )
    user = res.scalar_one_or_none()
    if not user:
        raise NotFoundException("User not found")
    resolve_org_scope(current_user, user.organization_id)

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    await db.commit()
    await db.refresh(user, ["role"])
    return user


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_permissions("users:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    user = res.scalar_one_or_none()
    if not user:
        raise NotFoundException("User not found")
    resolve_org_scope(current_user, user.organization_id)
    user.deleted_at = utc_now()
    user.is_active = False
    await db.commit()
    return MessageResponse(message="User deactivated")

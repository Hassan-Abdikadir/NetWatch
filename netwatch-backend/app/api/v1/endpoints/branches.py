from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import resolve_org_scope
from app.core.exceptions import NotFoundException
from app.core.permissions import require_permissions
from app.database.connection import get_db
from app.models.organization import Branch
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.organization import BranchCreate, BranchOut

router = APIRouter(prefix="/branches", tags=["Branches"])


@router.get("", response_model=List[BranchOut])
async def list_branches(
    organization_id: Optional[str] = Query(default=None),
    current_user: User = Depends(require_permissions("branches:read")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, organization_id)
    stmt = select(Branch)
    if org_id:
        stmt = stmt.where(Branch.organization_id == org_id)
    res = await db.execute(stmt.order_by(Branch.name))
    return res.scalars().all()


@router.post("", response_model=BranchOut)
async def create_branch(
    payload: BranchCreate,
    current_user: User = Depends(require_permissions("branches:write")),
    db: AsyncSession = Depends(get_db),
):
    org_id = resolve_org_scope(current_user, payload.organization_id)
    data = payload.model_dump(exclude={"organization_id"})
    branch = Branch(organization_id=org_id, **data)
    db.add(branch)
    await db.commit()
    await db.refresh(branch)
    return branch


@router.delete("/{branch_id}", response_model=MessageResponse)
async def delete_branch(
    branch_id: str,
    current_user: User = Depends(require_permissions("branches:write")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Branch).where(Branch.id == branch_id))
    branch = res.scalar_one_or_none()
    if not branch:
        raise NotFoundException("Branch not found")
    resolve_org_scope(current_user, branch.organization_id)
    await db.delete(branch)
    await db.commit()
    return MessageResponse(message="Branch deleted")

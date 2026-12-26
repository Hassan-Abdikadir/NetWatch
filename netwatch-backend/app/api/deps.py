from typing import Optional
import jwt
from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.constants import RoleSlug
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decode_token
from app.database.connection import get_db
from app.models.user import User


async def get_current_user(
    authorization: Optional[str] = Header(default=None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException("Missing Bearer token")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise UnauthorizedException("Invalid token type")
        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Invalid token payload")
    except jwt.PyJWTError:
        raise UnauthorizedException("Invalid or expired token")

    result = await db.execute(
        select(User)
        .options(selectinload(User.role), selectinload(User.organization))
        .where(User.id == user_id, User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise UnauthorizedException("User account is inactive or not found")
    return user


def resolve_org_scope(current_user: User, requested_org_id: Optional[str] = None) -> Optional[str]:
    """Enforce tenant isolation: Super Admin may query any org; others are locked to their org."""
    if current_user.role and current_user.role.slug == RoleSlug.SUPER_ADMIN.value:
        return requested_org_id or current_user.organization_id
    if not current_user.organization_id:
        raise ForbiddenException("User is not associated with an organization")
    if requested_org_id and requested_org_id != current_user.organization_id:
        raise ForbiddenException("Cross-organization access denied")
    return current_user.organization_id

import re
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.config import settings
from app.core.constants import ROLE_PERMISSIONS_MAP, RoleSlug
from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.database.connection import get_db
from app.models.organization import Branch, Organization
import secrets
from pydantic import BaseModel, EmailStr, Field
from app.database.base import utc_now
from app.database.redis import get_redis
from app.models.user import Invitation, Role, User, UserSession
from app.modules.audit.service import record_audit_log
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse, UserOut
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User)
        .options(selectinload(User.role))
        .where(User.email == payload.email.lower(), User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedException("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedException("Account is disabled")

    claims = {
        "org_id": user.organization_id,
        "role": user.role.slug if user.role else None,
    }
    access_token = create_access_token(user.id, claims)
    refresh_token = create_refresh_token(user.id, claims)

    session = UserSession(
        user_id=user.id,
        refresh_token_hash=hash_token(refresh_token),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
    )
    user.last_login_at = datetime.now(timezone.utc)
    db.add(session)
    await record_audit_log(
        db,
        action="auth.login",
        resource_type="user",
        resource_id=user.id,
        user_id=user.id,
        organization_id=user.organization_id,
        ip_address=request.client.host if request.client else None,
    )
    await db.commit()
    await db.refresh(user, ["role"])

    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user=user)


@router.post("/register", response_model=TokenResponse)
async def register(payload: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == payload.email.lower()))
    if existing.scalar_one_or_none():
        raise ConflictException("Email already registered")

    slug = re.sub(r"[^a-z0-9]+", "-", payload.organization_name.lower()).strip("-") or "org"
    org = Organization(name=payload.organization_name, slug=f"{slug}-{int(datetime.now().timestamp())}")
    db.add(org)
    await db.flush()

    branch = Branch(organization_id=org.id, name="Headquarters", code="HQ")
    db.add(branch)

    role_res = await db.execute(select(Role).where(Role.slug == RoleSlug.ORG_ADMIN.value))
    org_admin_role = role_res.scalar_one_or_none()
    if not org_admin_role:
        org_admin_role = Role(
            name="Organization Admin",
            slug=RoleSlug.ORG_ADMIN.value,
            permissions=ROLE_PERMISSIONS_MAP[RoleSlug.ORG_ADMIN],
        )
        db.add(org_admin_role)
        await db.flush()

    user = User(
        organization_id=org.id,
        branch_id=branch.id,
        role_id=org_admin_role.id,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.flush()

    claims = {"org_id": org.id, "role": org_admin_role.slug}
    access_token = create_access_token(user.id, claims)
    refresh_token = create_refresh_token(user.id, claims)
    db.add(
        UserSession(
            user_id=user.id,
            refresh_token_hash=hash_token(refresh_token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    await db.commit()
    await db.refresh(user, ["role"])
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user=user)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshRequest, db: AsyncSession = Depends(get_db)):
    try:
        decoded = decode_token(payload.refresh_token)
        if decoded.get("type") != "refresh":
            raise UnauthorizedException("Invalid refresh token")
    except jwt.PyJWTError:
        raise UnauthorizedException("Invalid or expired refresh token")

    token_h = hash_token(payload.refresh_token)
    sess_res = await db.execute(
        select(UserSession).where(
            UserSession.refresh_token_hash == token_h,
            UserSession.revoked_at.is_(None),
        )
    )
    session = sess_res.scalar_one_or_none()
    if not session:
        raise UnauthorizedException("Session revoked or not found")

    user_res = await db.execute(
        select(User).options(selectinload(User.role)).where(User.id == session.user_id)
    )
    user = user_res.scalar_one_or_none()
    if not user or not user.is_active:
        raise UnauthorizedException("User not active")

    claims = {"org_id": user.organization_id, "role": user.role.slug if user.role else None}
    new_access = create_access_token(user.id, claims)
    new_refresh = create_refresh_token(user.id, claims)
    session.refresh_token_hash = hash_token(new_refresh)
    await db.commit()
    return TokenResponse(access_token=new_access, refresh_token=new_refresh, user=user)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    payload: RefreshRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    token_h = hash_token(payload.refresh_token)
    res = await db.execute(
        select(UserSession).where(
            UserSession.refresh_token_hash == token_h,
            UserSession.user_id == current_user.id,
        )
    )
    session = res.scalar_one_or_none()
    if session:
        session.revoked_at = datetime.now(timezone.utc)
        await db.commit()
    return MessageResponse(message="Logged out successfully")


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)


class VerifyEmailRequest(BaseModel):
    token: str


class AcceptInvitationRequest(BaseModel):
    token: str
    full_name: str = Field(min_length=2, max_length=200)
    password: str = Field(min_length=8)


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(User).where(User.email == payload.email.lower(), User.deleted_at.is_(None)))
    user = res.scalar_one_or_none()
    if user:
        token = secrets.token_urlsafe(32)
        cache = await get_redis()
        await cache.set(f"pwd_reset:{hash_token(token)}", user.id, ex=1800)
        return MessageResponse(
            message="If the email exists, a reset link has been generated.",
            data={"dev_reset_token": token},
        )
    return MessageResponse(message="If the email exists, a reset link has been generated.")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    cache = await get_redis()
    key = f"pwd_reset:{hash_token(payload.token)}"
    user_id = await cache.get(key)
    if not user_id:
        raise UnauthorizedException("Invalid or expired reset token")
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if not user:
        raise UnauthorizedException("User not found")
    user.password_hash = hash_password(payload.new_password)
    await cache.delete(key)
    await db.commit()
    return MessageResponse(message="Password updated successfully")


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(payload: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    cache = await get_redis()
    key = f"email_verify:{hash_token(payload.token)}"
    user_id = await cache.get(key)
    if not user_id:
        raise UnauthorizedException("Invalid or expired verification token")
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalar_one_or_none()
    if user:
        user.is_verified = True
        await cache.delete(key)
        await db.commit()
    return MessageResponse(message="Email verified successfully")


@router.post("/accept-invitation", response_model=TokenResponse)
async def accept_invitation(payload: AcceptInvitationRequest, db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(Invitation).where(
            Invitation.token_hash == hash_token(payload.token),
            Invitation.accepted_at.is_(None),
        )
    )
    inv = res.scalar_one_or_none()
    if not inv or inv.expires_at < utc_now():
        raise UnauthorizedException("Invalid or expired invitation")

    user = User(
        organization_id=inv.organization_id,
        role_id=inv.role_id,
        email=inv.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    inv.accepted_at = utc_now()
    await db.flush()

    role_res = await db.execute(select(Role).where(Role.id == inv.role_id))
    role = role_res.scalar_one_or_none()
    claims = {"org_id": user.organization_id, "role": role.slug if role else None}
    access_token = create_access_token(user.id, claims)
    refresh_tok = create_refresh_token(user.id, claims)
    db.add(
        UserSession(
            user_id=user.id,
            refresh_token_hash=hash_token(refresh_tok),
            expires_at=utc_now() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        )
    )
    await db.commit()
    await db.refresh(user, ["role"])
    return TokenResponse(access_token=access_token, refresh_token=refresh_tok, user=user)

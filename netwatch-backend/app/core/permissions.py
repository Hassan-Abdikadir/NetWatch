from typing import Callable, List
from fastapi import Depends

from app.core.exceptions import ForbiddenException


def has_permission(user_permissions: List[str], required: str) -> bool:
    if "*" in user_permissions:
        return True
    if required in user_permissions:
        return True
    module = required.split(":")[0]
    if f"{module}:*" in user_permissions:
        return True
    return False


def require_permissions(*required_perms: str) -> Callable:
    """FastAPI dependency factory enforcing RBAC permissions."""
    from app.api.deps import get_current_user

    async def dependency(current_user=Depends(get_current_user)):
        user_perms = current_user.role.permissions if current_user.role else []
        for perm in required_perms:
            if not has_permission(user_perms, perm):
                raise ForbiddenException(f"Missing required permission: {perm}")
        return current_user

    return dependency

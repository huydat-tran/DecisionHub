"""Dependency kiểm tra quyền truy cập dành riêng cho Admin Module."""

from fastapi import Depends

from app.common.exceptions import ForbiddenException
from app.modules.auth.dependencies import get_current_user
from app.modules.users.models import User

ADMIN_ROLE_NAME = "ADMIN"
ADMIN_FORBIDDEN_MESSAGE = "Bạn không có quyền thực hiện thao tác này. Chỉ ADMIN được phép truy cập."


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Xác thực người dùng hiện tại có vai trò ADMIN hay không."""
    role_name = current_user.role.name.upper() if current_user.role else ""
    if role_name != ADMIN_ROLE_NAME:
        raise ForbiddenException(ADMIN_FORBIDDEN_MESSAGE)
    return current_user

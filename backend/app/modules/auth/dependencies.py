"""Dependency lấy người dùng hiện tại từ JWT access token."""

from collections.abc import Iterable

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.common.exceptions import ForbiddenException, UnauthorizedException
from app.core.database import get_db
from app.core.security import TOKEN_TYPE, decode_access_token
from app.modules.users.models import User
from app.modules.users.repository import get_user_by_id

# auto_error=False để tự trả về lỗi theo format chuẩn của dự án.
bearer_scheme = HTTPBearer(
    auto_error=False,
    description=(
        "JWT access token. Nhấn **Authorize** trên Swagger UI và dán token "
        "(lấy từ `POST /auth/login`) để gọi các API cần đăng nhập."
    ),
)

UNAUTHORIZED_MESSAGE = "Không có quyền truy cập. Vui lòng đăng nhập."
INVALID_TOKEN_MESSAGE = "Access token không hợp lệ hoặc đã hết hạn."
FORBIDDEN_MESSAGE = "Bạn không có quyền truy cập chức năng này."


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Xác thực Bearer token và trả về user tương ứng.

    Raises:
        UnauthorizedException: 401 nếu thiếu token, token không hợp lệ/hết hạn
            hoặc user trong token không còn tồn tại.
    """
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException(UNAUTHORIZED_MESSAGE)

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.PyJWTError:
        raise UnauthorizedException(INVALID_TOKEN_MESSAGE) from None

    if payload.get("type") != TOKEN_TYPE or not payload.get("sub"):
        raise UnauthorizedException(INVALID_TOKEN_MESSAGE)

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise UnauthorizedException(INVALID_TOKEN_MESSAGE) from None

    user = get_user_by_id(db, user_id)
    if user is None:
        raise UnauthorizedException(INVALID_TOKEN_MESSAGE)

    return user


class RoleChecker:
    """Dependency phân quyền theo vai trò, dùng được cho mọi router.

    Cách dùng trong router::

        @router.get("/items")
        def list_items(user: User = Depends(RoleChecker(["ADMIN"]))):
            ...

        @router.get("/shared")
        def shared(user: User = Depends(RoleChecker(["USER", "ADMIN"]))):
            ...

    Cơ chế: tái sử dụng `get_current_user` để xác thực token, nên thiếu token /
    token không hợp lệ vẫn trả 401 đúng như hiện tại. Chỉ khi đã xác thực
    thành công mà vai trò không nằm trong danh sách cho phép mới trả 403.
    """

    def __init__(self, allowed_roles: Iterable[str]) -> None:
        # So sánh không phân biệt hoa thường cho "admin" và "ADMIN" là như nhau.
        self.allowed_roles = {str(role).strip().upper() for role in allowed_roles}

    def __call__(self, user: User = Depends(get_current_user)) -> User:
        """Trả về user hiện tại nếu vai trò được phép, ngược lại trả 403."""
        role_name = user.role.name if user.role is not None else None
        if not role_name or role_name.strip().upper() not in self.allowed_roles:
            raise ForbiddenException(FORBIDDEN_MESSAGE)

        return user

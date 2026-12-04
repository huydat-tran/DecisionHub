"""Giao diện chung cho Query Filter Adapter.

Mỗi domain (Food, Travel, ...) triển khai một Adapter kế thừa `BaseQueryAdapter`
để ánh xạ field chuẩn của Decision Engine sang SQLAlchemy model/column.
"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any

from sqlalchemy.sql.elements import ColumnElement


class BaseQueryAdapter(ABC):
    """Giao diện chuẩn cho Adapter truy vấn lọc tại cơ sở dữ liệu."""

    @property
    @abstractmethod
    def domain(self) -> str:
        """Tên domain (ví dụ: 'food', 'travel')."""
        ...

    @property
    @abstractmethod
    def model(self) -> type:
        """SQLAlchemy ORM Model tương ứng."""
        ...

    @abstractmethod
    def get_base_conditions(self) -> Sequence[ColumnElement[bool]]:
        """Điều kiện cơ bản để lọc các bản ghi hợp lệ (vd: is_active=True, price>=0)."""
        ...

    @abstractmethod
    def get_order_by(self) -> Sequence[Any]:
        """Thứ tự sắp xếp mặc định (vd: Food.id.asc())."""
        ...

    @abstractmethod
    def build_field_clause(
        self,
        field_name: str,
        operator: str,
        expected: Any,
        *,
        dialect_name: str,
    ) -> ColumnElement[bool] | None:
        """Chuyển đổi một constraint thành biểu thức SQLAlchemy WHERE.

        Trả về None nếu điều kiện không phù hợp hoặc dialect không hỗ trợ
        để chuyển cho Python lọc ở bộ nhớ.
        """
        ...

    def get_load_options(
        self,
        remaining_constraints: dict[str, tuple[str, Any]],
        *,
        for_exclusion: bool = False,
        all_constraints: dict[str, tuple[str, Any]] | None = None,
    ) -> Sequence[Any]:
        """Tùy chọn tải quan hệ (options) tối ưu hóa truy vấn."""
        return ()

    def to_candidate_dict(self, entity: Any) -> dict[str, Any]:
        """Chuyển đổi ORM entity sang dict ứng viên chuẩn cho Decision Engine."""
        if isinstance(entity, dict):
            return entity
        return dict(getattr(entity, "__dict__", {}))


# Adapter Registry theo domain
_ADAPTER_REGISTRY: dict[str, BaseQueryAdapter] = {}


def register_adapter(adapter: BaseQueryAdapter) -> None:
    """Đăng ký adapter theo domain."""
    _ADAPTER_REGISTRY[adapter.domain] = adapter


def get_adapter(domain: str) -> BaseQueryAdapter | None:
    """Lấy adapter đã đăng ký theo domain."""
    return _ADAPTER_REGISTRY.get(domain)

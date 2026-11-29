"""Giao diện trừu tượng (Adapter) cho cơ chế chuyển đổi Hard Constraints sang SQL."""

from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.sql.elements import ColumnElement


class QueryFilterAdapter(ABC):
    """Định nghĩa contract ánh xạ giữa field chuẩn của domain và SQLAlchemy model."""

    @property
    @abstractmethod
    def domain(self) -> str:
        """Tên domain tương ứng trong hard_constraint_fields (vd: 'food', 'travel')."""

    @property
    @abstractmethod
    def model(self) -> type[Any]:
        """SQLAlchemy ORM model gốc của domain."""

    @abstractmethod
    def base_condition(self) -> ColumnElement[bool]:
        """Điều kiện nền luôn áp dụng khi truy vấn ứng viên (vd: is_active=True)."""

    @abstractmethod
    def id_column(self) -> Any:
        """Cột khóa chính dùng để đếm và sắp xếp ổn định khi lấy mẫu bị loại."""

    @abstractmethod
    def get_column(self, field_name: str) -> Any | None:
        """Trả về cột SQLAlchemy tương ứng với `field_name`, hoặc None nếu cần xử lý riêng."""

    def build_custom_clause(
        self,
        field_name: str,
        operator: str,
        expected: Any,
        *,
        dialect_name: str,
    ) -> ColumnElement[bool] | None:
        """Xây dựng biểu thức SQL cho các field quan hệ/phức tạp (vd: many-to-many).

        Trả về None nếu không phù hợp lọc tại SQL (để Python Filters xử lý).
        """
        return None

    def load_options(self, required_fields: set[str]) -> list[Any]:
        """Trả về danh sách SQLAlchemy loader options phù hợp với các field còn lọc ở Python."""
        return []

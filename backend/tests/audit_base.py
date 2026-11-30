"""Tiện ích dùng chung cho các file kiểm thử audit.

Cơ chế: dùng một database MySQL riêng (`decision_hub_audit_test`) thay vì
database production `decision_hub`. Database test được tạo/drop tự động nên
không ảnh hưởng dữ liệu thật. Dependency `get_db` của app được override
trỏ sang database test, nên không cần sửa `.env` hay config production.

Lý do không dùng SQLite in-memory: model `users.id` / `roles.id` khai báo
BigInteger autoincrement, SQLite không hỗ trợ autoincrement cho BigInteger
nên `INSERT` sẽ vi phạm NOT NULL constraint — sai khác với hành vi production.
"""

import sys
from pathlib import Path
from urllib.parse import quote_plus

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.database import Base  # noqa: E402

# Import model để Base.metadata biết đầy đủ bảng
from app.modules.users.models import Role, User  # noqa: E402,F401
from app.modules.decision.models import (  # noqa: E402,F401
    Decision,
    DecisionCriterion,
    DecisionResult,
    HardConstraint,
)
from app.modules.food.models_food import (  # noqa: E402,F401
    Food,
    FoodIngredient,
    Ingredient,
)
from app.modules.travel.models import TravelPlace  # noqa: E402,F401

TEST_DB_NAME = "decision_hub_audit_test"

ERROR_KEYS = {"success", "message", "data", "error_code", "errors", "path"}

MSG_NO_AUTH = "Không có quyền truy cập. Vui lòng đăng nhập."
MSG_BAD_TOKEN = "Access token không hợp lệ hoặc đã hết hạn."
MSG_BAD_CREDENTIALS = "Email hoặc mật khẩu không đúng."
MSG_VALIDATION = "Dữ liệu đầu vào không hợp lệ"


def _server_url() -> str:
    """URL kết nối tới MySQL server (không chọn database)."""
    password = quote_plus(settings.DB_PASSWORD) if settings.DB_PASSWORD else ""
    return (
        f"mysql+pymysql://{settings.DB_USER}:{password}"
        f"@{settings.DB_HOST}:{settings.DB_PORT}?charset=utf8mb4"
    )


def _test_db_url() -> str:
    password = quote_plus(settings.DB_PASSWORD) if settings.DB_PASSWORD else ""
    return (
        f"mysql+pymysql://{settings.DB_USER}:{password}"
        f"@{settings.DB_HOST}:{settings.DB_PORT}/{TEST_DB_NAME}?charset=utf8mb4"
    )


def create_test_database() -> None:
    """Tạo database test nếu chưa có (không đụng database production)."""
    engine = create_engine(_server_url(), isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS {TEST_DB_NAME} "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
    engine.dispose()


def drop_test_database() -> None:
    """Xóa database test sau khi chạy xong."""
    engine = create_engine(_server_url(), isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
    engine.dispose()


def build_engine():
    """Engine trỏ tới database test với đầy đủ schema."""
    create_test_database()
    engine = create_engine(_test_db_url(), pool_pre_ping=True)
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return engine


def make_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)

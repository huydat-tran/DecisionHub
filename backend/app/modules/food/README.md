# Module Food – DecisionHub Backend

Phân hệ **Food (WhatShouldIEat)** quản lý danh mục món ăn, nguyên liệu và cung cấp API CRUD phục vụ cả giao diện người dùng (`frontend/pages/food.html`) lẫn trang quản trị (`frontend/admin/pages/foods.html`).

---

## 1. Cấu trúc thư mục

```text
backend/app/modules/
├── food/
│   ├── models_food.py       # SQLAlchemy 2.x models: Food, Ingredient, FoodIngredient
│   ├── schemas_food.py      # Pydantic v2 schemas & validators (FoodOut, FoodCreate, FoodUpdate, ...)
│   ├── repository_food.py   # Tầng truy vấn MySQL (foods & ingredients)
│   ├── services.py          # Nghiệp vụ CRUD, kiểm tra dữ liệu và quản lý transaction
│   ├── router_food.py       # Router công khai (/api/v1/food): danh sách & chi tiết món đang hoạt động
│   ├── README.md            # Tài liệu module
│   └── TEST_REPORT.md       # Báo cáo kết quả kiểm thử API Food
└── admin/
    └── router_food.py       # Router quản trị (/api/v1/admin/food): CRUD món ăn đầy đủ
```

**Luồng xử lý chuẩn:**

```text
Frontend (User)  --HTTP--> food/router_food.py  ──┐
                                                  ├─► food/services.py ──► food/repository_food.py ──► MySQL
Frontend (Admin) --HTTP--> admin/router_food.py ──┘
```

---

## 2. Mô hình dữ liệu (`models_food.py`)

| Bảng | Vai trò | Cột chính | Ràng buộc |
|---|---|---|---|
| `foods` | Lưu thông tin món ăn | `id`, `name`, `description`, `price` (VND), `meal_type`, `prep_time` (phút), `image_url`, `tags` (JSON), `is_active`, `created_at` | `price >= 0`, `prep_time >= 0` |
| `ingredients` | Danh mục nguyên liệu dùng chung | `id`, `name` | `name` là `UNIQUE` |
| `food_ingredients` | Bảng trung gian N–N giữa `foods` và `ingredients` | `food_id`, `ingredients_id` | `ON DELETE CASCADE` |

- `meal_type` hợp lệ: `breakfast`, `lunch`, `dinner`, `snack`.
- `tags` lưu mảng JSON (VD: `["nước", "truyền thống", "nóng"]`), tự loại khoảng trắng và phần tử trùng không phân biệt hoa thường.
- `ingredients` khi tạo/cập nhật chấp nhận cả dạng `["Thịt bò", "Hành lá"]` lẫn `[{"name": "Thịt bò"}]`; hệ thống tự tái sử dụng nguyên liệu có sẵn trong bảng `ingredients` hoặc tạo mới nếu chưa tồn tại.

---

## 3. Danh sách API

### Công khai — `app/modules/food/router_food.py` (`/api/v1/food`)

| Method | Endpoint | HTTP Status | Mô tả |
|---|---|---|---|
| `GET` | `/api/v1/food` | `200 OK` | Lấy danh sách món ăn đang hoạt động (`is_active = true`). |
| `GET` | `/api/v1/food/{food_id}` | `200 OK` / `404` / `422` | Xem chi tiết món ăn đang hoạt động kèm `ingredients` và `tags`. |

### Quản trị — `app/modules/admin/router_food.py` (`/api/v1/admin/food`)

| Method | Endpoint | Query / Body | HTTP Status | Mô tả |
|---|---|---|---|---|
| `GET` | `/api/v1/admin/food` | `?include_inactive=true\|false` | `200 OK` | Lấy toàn bộ danh sách món ăn cho Admin (mặc định gồm cả món tạm ngưng). |
| `GET` | `/api/v1/admin/food/{food_id}` | — | `200 OK` / `404` / `422` | Xem chi tiết món ăn bất kỳ theo ID (kể cả món tạm ngưng). |
| `POST` | `/api/v1/admin/food` | JSON `FoodCreate` | `201 Created` / `422` | Thêm món ăn mới kèm nhãn và nguyên liệu. |
| `PUT` | `/api/v1/admin/food/{food_id}` | JSON `FoodUpdate` | `200 OK` / `400` / `404` / `422` | Cập nhật thông tin món ăn (toàn bộ hoặc một phần trường). |
| `DELETE` | `/api/v1/admin/food/{food_id}` | — | `200 OK` / `404` | Xoá món ăn theo ID (tự xoá liên kết trong `food_ingredients`). |

### Ví dụ payload `POST /api/v1/admin/food`

```json
{
  "name": "Phở bò tái",
  "price": 45000,
  "meal_type": "breakfast",
  "prep_time": 15,
  "description": "Nước dùng ninh xương ngọt thanh, thịt bò tái mềm.",
  "image_url": "https://example.com/pho.jpg",
  "tags": ["nước", "truyền thống", "nóng"],
  "ingredients": ["Bánh phở", "Thịt bò", "Hành lá"],
  "is_active": true
}
```

### Cấu trúc Response chuẩn

- **Thành công:** `{"success": true, "message": "...", "data": ...}`
- **Lỗi (chuẩn `app/common/exceptions.py`):** `{"success": false, "message": "...", "data": ..., "error_code": "...", "errors": ..., "path": "..."}`

---

## 4. Khởi chạy & Dữ liệu mẫu

Chạy từ thư mục `backend/`:

```bash
# 1. Tạo bảng theo migration Alembic
alembic upgrade head

# 2. Nạp dữ liệu mẫu món ăn & nguyên liệu (an toàn khi chạy lại nhiều lần)
mysql -u root -p decision_hub < sql/seeds/foods.sql

# 3. Khởi động API server
python -m uvicorn app.main:app --reload
```

Tài liệu tương tác Swagger UI: `http://127.0.0.1:8000/docs`

---

## 5. Giới hạn & Lưu ý hiện tại

- **Phân quyền Admin (`shortcut`):** Các endpoint trong `app/modules/admin/router_food.py` (`/api/v1/admin/food`) hiện chưa gắn dependency kiểm tra JWT role `ADMIN` vì `frontend/admin/` chưa tích hợp luồng đăng nhập. Cần bổ sung kiểm tra quyền `ADMIN` ngay khi Admin Console nối với `/auth/login`.
- **Gợi ý WSM (Recommendation):** Logic gợi ý món ăn theo tiêu chí thuộc module `app/modules/decision/` (`POST /api/v1/decisions/food/recommend`), tách biệt khỏi CRUD danh mục tại module `food`.

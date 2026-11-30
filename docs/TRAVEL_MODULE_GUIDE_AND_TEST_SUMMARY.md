# HƯỚNG DẪN CÀI ĐẶT MÔI TRƯỜNG, CẤU HÌNH `.env`, CHẠY MODULE TRAVEL & TỔNG HỢP KẾT QUẢ KIỂM THỬ

> **Nhánh thực hiện:** `feature/travel_4`  
> **Kiến trúc dự án:** Modular Monolith (`FastAPI` + `SQLAlchemy 2.x` + `MySQL 8` + `Alembic` + `Vanilla HTML/CSS/JS` + `Bootstrap 5.0.2` + `Axios`)  
> **Module phụ trách:** Travel (Khám phá & Đề xuất du lịch thông minh)

---

## 1. Tổng quan module phụ trách

Module **Travel (`app/modules/travel/`)** kết hợp cùng **Decision Engine (`app/modules/decision/`)** và hệ thống giao diện **Frontend Travel** chịu trách nhiệm cung cấp tính năng khám phá danh mục điểm đến và đề xuất du lịch thông minh bằng mô hình chấm điểm đa tiêu chí WSM (Weighted Sum Model).

| Thành phần | Vị trí trong mã nguồn | Chức năng chính |
|---|---|---|
| **Database Models & Seeds** | `backend/app/modules/travel/models.py`<br>`backend/sql/seeds/travel_places.sql` | Định nghĩa ORM model `TravelPlace`, Enum `TravelRegion` (North, Central, South), và seed dữ liệu chuẩn cho các địa điểm du lịch (Vịnh Hạ Long, Hội An, Phú Quốc, Sapa,...). |
| **Travel Adapter & Decision Engine** | `backend/app/modules/decision/adapters/travel_adapter.py`<br>`backend/app/modules/decision/service.py` | Chuyển đổi dữ liệu `TravelPlace` thành `Candidate` chuẩn, ánh xạ trọng số tiêu chí du lịch mặc định (`cost` 40%, `duration` 35%, `activities` 25%), kích hoạt pipeline WSM lọc điều kiện và xếp hạng. |
| **Travel Repository & Services** | `backend/app/modules/travel/repository.py`<br>`backend/app/modules/travel/services.py` | Truy vấn cơ sở dữ liệu `TravelPlace`, cơ chế tự động fallback sang `RAW_MOCK_TRAVEL_CANDIDATES` khi DB trống, đóng gói kết quả cho router. |
| **Travel API Router** | `backend/app/modules/travel/router.py`<br>`backend/app/modules/travel/schemas.py` | Cung cấp endpoint:<br>• `GET /api/v1/travel`: Lấy toàn bộ danh sách điểm đến du lịch.<br>• `POST /api/v1/travel/recommend`: Gợi ý điểm đến tối ưu dựa trên ngân sách, thời lượng, miền, sở thích.<br>• `GET /api/v1/travel/{destination_id}`: Chi tiết địa điểm. |
| **Frontend Khám phá du lịch** | `frontend/pages/travel.html`<br>`frontend/js/pages/travel.js`<br>`frontend/css/travel.css` | Giao diện danh mục điểm đến: tìm kiếm tức thì theo tên/tỉnh thành, lọc nhanh theo chip miền, sắp xếp giá/thời lượng, xem chi tiết qua modal `#detail_travel`, nút chuyển nhanh sang trang đề xuất. |
| **Frontend Đề xuất du lịch** | `frontend/pages/travel-results.html`<br>`frontend/js/pages/travel-result.js` | Form nhập tiêu chí đề xuất (ngân sách, số ngày, sở thích, miền, số lượng gợi ý), hiển thị kết quả xếp hạng WSM, biểu đồ SVG đóng góp tiêu chí, danh sách ứng viên bị loại. |

---

## 2. Hướng dẫn cài đặt môi trường

### 2.1. Yêu cầu hệ thống

| Công cụ | Phiên bản tối thiểu | Phiên bản khuyến nghị | Ghi chú |
|---|---|---|---|
| **Python** | `3.10+` | `3.11+` / `3.13` | Dùng cho FastAPI Backend, SQLAlchemy, Pytest, Ruff |
| **MySQL Server** | `8.0+` | `8.0+` | Bắt buộc charset `utf8mb4` (`utf8mb4_unicode_ci`) |
| **Trình duyệt Web** | Hiện đại (Chrome, Edge, Firefox) | Bất kỳ | Hỗ trợ ES6+, Fetch/Axios, Bootstrap 5.0.2 |

### 2.2. Khởi tạo môi trường ảo Python & Cài đặt dependencies

Mở Terminal tại thư mục dự án `DecisionHub-1/`:

**Trên Windows (PowerShell):**
```powershell
# 1. Di chuyển vào thư mục backend
cd backend

# 2. Tạo môi trường ảo .venv
python -m venv .venv

# 3. Kích hoạt môi trường ảo
.\.venv\Scripts\Activate.ps1

# 4. Nâng cấp pip và cài đặt thư viện
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Trên macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3. Cấu hình file `.env`

Tạo file `backend/.env` bằng cách sao chép từ `backend/.env.example`:

**Windows PowerShell:**
```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**
```bash
cp .env.example .env
```

### Nội dung cấu hình tiêu chuẩn trong `backend/.env`:
```ini
APP_NAME=DecisionHub

# ---- Database MySQL ----
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=decision_hub

# ---- CORS ----
CORS_ORIGINS=*

# ---- JWT ----
# Sinh key ngẫu nhiên an toàn:
# python -c "import secrets; print(secrets.token_urlsafe(32))"
JWT_SECRET_KEY=c3f19385b2e56e09a34d284a1234567890abcdef1234567890abcdef12345678
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> **Cơ chế Fallback thông minh:** Nếu chưa khởi chạy MySQL hoặc chưa nạp seed data, tầng `repository.py` của Travel tự động phát hiện và chuyển sang dữ liệu mẫu `RAW_MOCK_TRAVEL_CANDIDATES`. Do đó backend vẫn có thể chạy và phản hồi API đầy đủ mà không bị crash.

---

## 4. Khởi tạo Database & Nạp dữ liệu mẫu (Khi dùng MySQL)

Nếu sử dụng MySQL Server cục bộ, tạo cơ sở dữ liệu và nạp dữ liệu địa điểm du lịch bằng các lệnh sau:

```bash
# 1. Tạo database và các bảng cơ sở
mysql -u root -p < sql/init.sql

# 2. Nạp dữ liệu điểm đến du lịch
mysql -u root -p decision_hub < sql/seeds/travel_places.sql
```

---

## 5. Hướng dẫn chạy module

### 5.1. Khởi chạy Backend API
Đảm bảo đang ở thư mục `backend/` và môi trường `.venv` đã được kích hoạt:
```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- **Tài liệu Swagger OpenAPI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **API Health Check:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 5.2. Khởi chạy Frontend
Frontend là ứng dụng Single/Multi Page thuần (HTML, CSS, JS), có thể phục vụ bằng bất kỳ HTTP Server tĩnh nào:

**Cách 1: Dùng module HTTP của Python**
```powershell
# Mở một cửa sổ Terminal mới
cd frontend
python -m http.server 5500
```

**Cách 2: Dùng VS Code Live Server**
- Chuột phải vào file `frontend/pages/travel.html` hoặc `frontend/pages/travel-results.html` $\to$ Chọn **Open with Live Server**.

### 5.3. Trải nghiệm các luồng tính năng trên trình duyệt

1. **Trang Khám phá du lịch (Catalog):**
   - Địa chỉ: [http://127.0.0.1:5500/pages/travel.html](http://127.0.0.1:5500/pages/travel.html)
   - **Tìm kiếm tức thì:** Nhập từ khóa tên địa danh hoặc tỉnh thành vào ô tìm kiếm để lọc thẻ ngay lập tức.
   - **Lọc theo miền:** Bấm chọn các chip `Tất cả`, `Miền Bắc`, `Miền Trung`, `Miền Nam`.
   - **Sắp xếp:** Lựa chọn sắp xếp theo Chi phí (thấp $\to$ cao) hoặc Thời lượng (ngắn $\to$ dài).
   - **Xem chi tiết:** Bấm nút "Xem chi tiết" để mở modal hiển thị mô tả, chi phí, thời lượng và các hoạt động nổi bật.
   - **Điều hướng:** Bấm nút `✈ Gợi ý du lịch theo tiêu chí` trên header để chuyển sang trang đề xuất thông minh.

2. **Trang Đề xuất du lịch (Smart Recommendation):**
   - Địa chỉ: [http://127.0.0.1:5500/pages/travel-results.html](http://127.0.0.1:5500/pages/travel-results.html)
   - **Thiết lập tiêu chí:**
     - Ngân sách tối đa (hoặc bấm chọn chip nhanh `3 Triệu`, `5 Triệu`, `10 Triệu`, `15 Triệu`).
     - Thời gian chuyến đi tối đa (1 ngày đến >5 ngày).
     - Sở thích / Hoạt động mong muốn (Biển đảo, Nghỉ dưỡng, Leo núi trekking, Ẩm thực,...).
     - Khu vực địa lý (Miền Bắc, Miền Trung, Miền Nam).
     - Số lượng kết quả hiển thị.
   - **Xem kết quả WSM:**
     - Bấm nút **"Tìm gợi ý phù hợp"** $\to$ Hệ thống gọi `POST /api/v1/travel/recommend`.
     - Hiển thị Top 1 nổi bật, danh sách bảng xếp hạng chấm điểm kèm tổng điểm WSM (thang 100).
     - Bấm vào từng địa điểm để xem thẻ giải thích: lý do được chọn, biểu đồ trực quan đóng góp tiêu chí (Chi phí, Thời lượng, Hoạt động).
     - Khu vực "Địa điểm không phù hợp" giải thích rõ lý do địa điểm nào bị loại trừ (do vượt ngân sách, vượt thời gian hoặc không khớp khu vực).

---

## 6. Tổng hợp kết quả kiểm thử (Test Summary)

### 6.1. Bảng kết quả kiểm thử 4 kịch bản trọng tâm (Core Test Scenarios)

Dưới đây là chi tiết kết quả kiểm thử thực tế của 4 kịch bản theo yêu cầu nghiệp vụ đối với API Đề xuất Du lịch (`POST /api/v1/travel/recommend`):

| Kịch bản kiểm thử | Dữ liệu đầu vào (Payload) | Mã HTTP | Kết quả thực tế & Dữ liệu trả về | Đánh giá |
|:---|:---|:---:|:---|:---:|
| **1. Dữ liệu đúng (Valid Data)** | `budget_max: 700000`<br>`max_duration: 7.0`<br>`region: "Bắc"`<br>`preferred_activities: ["thuyền", "hang động"]`<br>`limit: 3` | **`200 OK`** | • `success: true`<br>• Trả về đúng Top điểm đến (Vịnh Hạ Long, Tràng An) xếp hạng theo WSM Score giảm dần.<br>• Có đầy đủ `rank`, `score` (0–100), `criteria_scores` (cost, duration, activities) và 1–3 `reasons` giải thích thực tế. | **PASSED** |
| **2. Ngân sách quá thấp (Budget Too Low)** | `budget_max: 50000` | **`200 OK`** | • `success: true`<br>• `items: []`, `total: 0`, `total_excluded: 4`<br>• Thông báo hướng dẫn: *"Không có địa điểm nào thỏa mãn toàn bộ điều kiện. Hãy thử tăng ngân sách tối đa..."*<br>• `excluded_items`: Chi tiết 4 địa điểm kèm lý do chi phí vượt quá ngân sách 50.000đ. | **PASSED** |
| **3. Không có địa điểm phù hợp (No Matching)** | `region: "Nam"` (DB test hiện chỉ có điểm đến miền Bắc và miền Trung) | **`200 OK`** | • `success: true`<br>• `items: []`, `total: 0`, `total_excluded: 4`<br>• Thông báo: *"Không có địa điểm nào thỏa mãn toàn bộ điều kiện..."*<br>• `excluded_items`: Giải thích rõ cả 4 địa điểm bị loại do không khớp khu vực yêu cầu. | **PASSED** |
| **4. Thiếu Token (Missing Token Behavior)** | Không gửi header `Authorization` (hoặc gửi token trống) | **`200 OK`** *(Guest)*<br>hoặc<br>**`401`** *(Auth endpoints)* | • **Endpoint Travel Recommend:** Cho phép khách vãng lai (Guest) sử dụng đề xuất bình thường, trả về `200 OK` và danh sách gợi ý.<br>• **Endpoint yêu cầu bảo vệ (như `/api/v1/decisions/history`):** Chặn truy cập với mã lỗi `401 Unauthorized`. | **PASSED** |

---

### 6.2. Kiểm thử tự động Backend (`pytest`)

Toàn bộ các ca kiểm thử cho Adapter, WSM Scoring, Constraint Filters và Recommendation API của Travel đều được tự động hóa:

```powershell
cd backend
python -m pytest tests/test_travel_adapter.py tests/test_travel_recommend.py -v
```

**Kết quả: 22/22 test cases PASSED (Tỷ lệ đạt 100%)**

| STT | Tập tin kiểm thử | Ca kiểm thử (Test Case) | Kết quả | Ý nghĩa kiểm thử |
|:---:|---|---|:---:|---|
| 1 | `test_travel_recommend.py` | `test_case_1_valid_data` | **PASSED** | **[TC1]** Dữ liệu hợp lệ, trả về kết quả xếp hạng WSM và giải thích |
| 2 | `test_travel_recommend.py` | `test_case_2_budget_too_low` | **PASSED** | **[TC2]** Ngân sách quá thấp, loại trừ chính xác và thông báo tăng ngân sách |
| 3 | `test_travel_recommend.py` | `test_case_3_no_matching_destination` | **PASSED** | **[TC3]** Không có địa điểm phù hợp khu vực, trả danh sách rỗng và lý do loại |
| 4 | `test_travel_recommend.py` | `test_case_4_missing_token_behavior` | **PASSED** | **[TC4]** Thiếu token: Guest recommend 200 OK, chặn 401 với endpoint bảo mật |
| 5 | `test_travel_adapter.py` | `test_adapt_travel_place_orm` | **PASSED** | Chuyển đổi thành công ORM Model sang `Candidate` chuẩn của Engine |
| 6 | `test_travel_adapter.py` | `test_adapt_dict_candidate_with_aliases` | **PASSED** | Chuẩn hóa dictionary với các alias trường (`city_province`, `cost`,...) |
| 7 | `test_travel_adapter.py` | `test_adapt_candidate_with_missing_fields_graceful` | **PASSED** | Đảm bảo hệ thống không sập khi ứng viên thiếu trường tùy chọn |
| 8 | `test_travel_adapter.py` | `test_adapt_candidates_batch` | **PASSED** | Chuyển đổi hàng loạt danh sách ứng viên du lịch |
| 9 | `test_travel_adapter.py` | `test_default_travel_criteria` | **PASSED** | Bộ tiêu chí mặc định chuẩn rubric: Cost (0.4), Duration (0.35), Activities (0.25) |
| 10 | `test_travel_adapter.py` | `test_adapt_criteria_with_custom_weights` | **PASSED** | Tùy chỉnh trọng số hợp lệ theo nhu cầu người dùng |
| 11 | `test_travel_adapter.py` | `test_adapt_criteria_invalid_custom_weights_raises` | **PASSED** | Chặn lỗi khi tổng trọng số khác 1.0 hoặc trọng số âm |
| 12 | `test_travel_adapter.py` | `test_adapt_criteria_from_db_models` | **PASSED** | Nạp và thích ứng tiêu chí từ cơ sở dữ liệu `DecisionCriteria` |
| 13 | `test_travel_adapter.py` | `test_end_to_end_travel_decision_pipeline` | **PASSED** | Luồng tích hợp từ dữ liệu du lịch $\to$ WSM Pipeline $\to$ Kết quả xếp hạng |
| 14 | `test_travel_recommend.py` | `test_list_travel_places` | **PASSED** | Endpoint `GET /api/v1/travel` trả về danh mục điểm đến chính xác |
| 15 | `test_travel_recommend.py` | `test_recommend_travel_all_places_ranked_wsm` | **PASSED** | Toàn bộ ứng viên hợp lệ được xếp hạng điểm WSM giảm dần |
| 16 | `test_travel_recommend.py` | `test_filter_by_budget_max` | **PASSED** | Lọc chặn cứng (hard constraint) chính xác các địa điểm vượt ngân sách |
| 17 | `test_travel_recommend.py` | `test_filter_by_max_duration` | **PASSED** | Lọc chặn cứng các địa điểm có thời lượng vượt giới hạn |
| 18 | `test_travel_recommend.py` | `test_combined_filters_budget_duration_region`| **PASSED** | Kết hợp đồng thời bộ lọc ngân sách + thời lượng + khu vực miền |
| 19 | `test_travel_recommend.py` | `test_preferred_activities_boosts_ranking` | **PASSED** | Tăng điểm số và thứ hạng khi địa điểm khớp hoạt động mong muốn |
| 20 | `test_travel_recommend.py` | `test_no_valid_candidates_when_budget_too_low`| **PASSED** | Trả danh sách rỗng kèm gợi ý nới điều kiện khi không có điểm đến thỏa mãn |
| 21 | `test_travel_recommend.py` | `test_validation_negative_budget_and_duration_rejected`| **PASSED** | Trả mã lỗi `422 Unprocessable Entity` khi tham số ngân sách/thời lượng âm |
| 22 | `test_travel_recommend.py` | `test_decisions_router_alias` | **PASSED** | Endpoint alias `/api/v1/decisions/travel/recommend` đồng nhất với router Travel |

### 6.3. Kiểm tra chất lượng mã nguồn & Linter (`ruff`)

```powershell
cd backend
python -m ruff check app/modules/travel/ tests/test_travel_recommend.py
```
- **Kết quả:** `All checks passed!`
- Không có cảnh báo linter, tuân thủ chuẩn formatting, import có thứ tự và không tồn tại biến thừa/code chết.

### 6.3. Kiểm tra bảo mật & Quy tắc Frontend
- **Phòng chống XSS:** Mọi dữ liệu địa điểm, tên thành phố, mô tả hiển thị động đều được xử lý qua `escapeHtml()` trong `frontend/js/utils.js`.
- **Không dùng Inline JavaScript:** Không dùng thuộc tính `onclick`, toàn bộ sự kiện gắn qua `addEventListener` phân tách trong `travel.js` và `travel-result.js`.
- **Design System:** Tuân thủ chuẩn Green SaaS (Roboto font, bảng màu biến CSS `--color-primary`, `--color-surface`, các class chuẩn `.dh-btn`, `.dh-card`, chip chọn lọc trạng thái).

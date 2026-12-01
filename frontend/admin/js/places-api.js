// DecisionHub Admin · Lớp gọi API cho danh mục địa điểm du lịch.
// Dùng chung instance axios + JWT của frontend/js/api.js (không tạo instance mới).
// Mọi lệnh gọi đều dùng authMode "required" để backend kiểm tra quyền ADMIN.

const ADM_PLACES_BASE = "/api/v1/admin/places";
const ADM_PLACES_PAGE_SIZE = 100; // giới hạn tối đa của backend

/** Lấy toàn bộ địa điểm (tự chia trang theo total trả về từ backend). */
async function admPlacesApiList() {
  const items = [];
  let total = 0;
  let offset = 0;

  do {
    const response = await api.get(
      ADM_PLACES_BASE,
      { limit: ADM_PLACES_PAGE_SIZE, offset },
      { authMode: "required" },
    );
    const data = response.data || {};
    items.push(...(data.items || []));
    total = data.total || 0;
    offset += ADM_PLACES_PAGE_SIZE;
  } while (items.length < total);

  return items;
}

/** Tạo mới địa điểm -> trả về TravelPlaceOut. */
function admPlacesApiCreate(payload) {
  return api
    .post(ADM_PLACES_BASE, payload, { authMode: "required" })
    .then((response) => response.data);
}

/** Cập nhật một phần địa điểm -> trả về TravelPlaceOut. */
function admPlacesApiUpdate(id, payload) {
  return api
    .patch(`${ADM_PLACES_BASE}/${id}`, payload, { authMode: "required" })
    .then((response) => response.data);
}

/** Xoá địa điểm -> trả về { id, name } của bản ghi đã xoá. */
function admPlacesApiDelete(id) {
  return api
    .delete(`${ADM_PLACES_BASE}/${id}`, { authMode: "required" })
    .then((response) => response.data);
}

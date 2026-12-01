// Kiem thu nhanh cho frontend/admin/js/places-api.js (khong can browser):
// kiem tra duong dan, method, params, authMode va payload gui len Backend.
//
// Chay: node frontend/tests/admin-places-api.test.js

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const apiSource = fs.readFileSync(path.join(__dirname, "..", "js", "api.js"), "utf8");
const placesApiSource = fs.readFileSync(
  path.join(__dirname, "..", "admin", "js", "places-api.js"),
  "utf8",
);

// Stub axios: gom lai moi request de kiem tra method/url/params/data/authMode.
// __responses là hàng đợi response trả về cho từng request (pop theo thứ tự).
const stub = `
const calls = [];
const __responses = [];
const axios = {
  create: () => ({
    interceptors: { request: { use: () => {} }, response: { use: () => {} } },
    request: (cfg) => {
      calls.push(cfg);
      return Promise.resolve({ data: __responses.shift() });
    },
  }),
};
const CONFIG = { API_BASE_URL: "http://127.0.0.1:8000" };
const localStorage = (() => { let s = {}; return { getItem: (k) => (k in s ? s[k] : null), setItem: (k, v) => { s[k] = String(v); }, removeItem: (k) => { delete s[k]; } }; })();
globalThis.localStorage = localStorage;
const window = { location: { pathname: "/frontend/admin/pages/places.html", search: "" }, atob: (s) => Buffer.from(s, "base64").toString("binary") };
globalThis.window = window;
`;

const context = vm.createContext({ console, Buffer, setTimeout, URLSearchParams });
vm.runInContext(
  stub +
    apiSource +
    "\n" +
    placesApiSource +
    "\nglobalThis.__calls = calls; globalThis.__responses = __responses;",
  context,
);

const results = [];
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  results.push({ ok, name, actual, expected });
}

// Token hợp lệ -> authMode "required" được gửi kèm Authorization header.
const validJwt =
  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9." +
  Buffer.from(
    JSON.stringify({ sub: "1", exp: Math.floor(Date.now() / 1000) + 3600 }),
  ).toString("base64url") +
  ".sig";
context.localStorage.setItem("token", validJwt);

(async () => {
  // 1. Danh sach: GET /api/v1/admin/places voi limit/offset va authMode "required".
  context.__responses.push({
    success: true,
    data: { items: [{ id: 1, name: "A" }], total: 1, limit: 100, offset: 0 },
  });
  const items = await context.admPlacesApiList();
  check("list tra ve 1 item", items.length, 1);
  check("list method", context.__calls[0].method, "get");
  check("list url", context.__calls[0].url, "/api/v1/admin/places");
  check("list params", context.__calls[0].params, { limit: 100, offset: 0 });
  check("list authMode", context.__calls[0].authMode, "required");

  // 2. Tao moi: POST /api/v1/admin/places, payload trung khop TravelPlaceCreateRequest.
  const createPayload = {
    name: "Test",
    province_city: "Quang Nam",
    region: "Trung",
    activity_type: "Văn hóa lịch sử",
    estimated_cost: 100000,
    estimated_duration: 8,
    description: null,
    highlights: ["a", "b"],
    image_url: null,
    is_active: true,
    rating: 4.5,
  };
  context.__responses.push({ success: true, data: { id: 9, ...createPayload } });
  const created = await context.admPlacesApiCreate(createPayload);
  check("create method", context.__calls[1].method, "post");
  check("create url", context.__calls[1].url, "/api/v1/admin/places");
  check("create payload", context.__calls[1].data, createPayload);
  check("create tra ve id", created.id, 9);

  // 3. Cap nhat: PATCH /api/v1/admin/places/{id}.
  const updatePayload = { name: "Moi", is_active: false };
  context.__responses.push({ success: true, data: { id: 9, ...updatePayload } });
  await context.admPlacesApiUpdate(9, updatePayload);
  check("update method", context.__calls[2].method, "patch");
  check("update url", context.__calls[2].url, "/api/v1/admin/places/9");
  check("update payload", context.__calls[2].data, updatePayload);
  check("update authMode", context.__calls[2].authMode, "required");

  // 4. Xoa: DELETE /api/v1/admin/places/{id}.
  context.__responses.push({ success: true, data: { id: 9, name: "Moi" } });
  const deleted = await context.admPlacesApiDelete(9);
  check("delete method", context.__calls[3].method, "delete");
  check("delete url", context.__calls[3].url, "/api/v1/admin/places/9");
  check("delete tra ve id", deleted.id, 9);

  // 5. Phan trang: total > 100 -> phai goi nhieu lan voi offset tang dan.
  context.__calls.length = 0;
  context.__responses.push({
    success: true,
    data: { items: new Array(100).fill({ id: 1 }), total: 150, limit: 100, offset: 0 },
  });
  context.__responses.push({
    success: true,
    data: { items: new Array(50).fill({ id: 2 }), total: 150, limit: 100, offset: 100 },
  });
  const paged = await context.admPlacesApiList();
  check("pagination goi 2 lan", context.__calls.length, 2);
  check("pagination params lan 1", context.__calls[0].params, { limit: 100, offset: 0 });
  check("pagination params lan 2", context.__calls[1].params, { limit: 100, offset: 100 });
  check("pagination gom du 150 item", paged.length, 150);

  const failed = results.filter((r) => !r.ok);
  results.forEach((r) => {
    console.log(
      `${r.ok ? "PASS" : "FAIL"} - ${r.name}` +
        (r.ok ? "" : ` (expected ${JSON.stringify(r.expected)}, got ${JSON.stringify(r.actual)})`),
    );
  });
  console.log(`\n${results.length - failed.length}/${results.length} test pass`);
  process.exit(failed.length ? 1 : 0);
})();

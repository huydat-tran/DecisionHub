// Kiem thu nhanh cho frontend/admin/js/pages/places.js:
// kiem tra truong Rating trong modal Them dia diem (gui payload, gia tri rong, ngoai gioi han).
//
// Chay: node frontend/tests/admin-places-rating.test.js

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const placesJs = fs.readFileSync(
  path.join(__dirname, "..", "admin", "js", "pages", "places.js"),
  "utf8",
);
const commonJs = fs.readFileSync(
  path.join(__dirname, "..", "admin", "js", "common.js"),
  "utf8",
);

const results = [];
function check(name, actual, expected) {
  const ok = JSON.stringify(actual) === JSON.stringify(expected);
  results.push({ ok, name, actual, expected });
}

// ---------------------------------------------------------------- Mock DOM

function createEl(id) {
  const classes = new Set();
  const attrs = {};
  const listeners = {};
  return {
    id,
    value: "",
    textContent: "",
    innerHTML: "",
    className: "",
    hidden: false,
    checked: false,
    disabled: false,
    dataset: {},
    parentElement: null,
    classList: {
      add: (...c) => c.forEach((x) => classes.add(x)),
      remove: (...c) => c.forEach((x) => classes.delete(x)),
      contains: (c) => classes.has(c),
    },
    setAttribute: (k, v) => {
      attrs[k] = String(v);
    },
    removeAttribute: (k) => {
      delete attrs[k];
    },
    getAttribute: (k) => (k in attrs ? attrs[k] : null),
    addEventListener: (ev, fn) => {
      listeners[ev] = fn;
    },
    dispatch: (ev, obj = {}) => {
      if (listeners[ev]) listeners[ev]({ preventDefault: () => {}, ...obj });
    },
    querySelector: () => null,
    querySelectorAll: () => [],
    closest: () => null,
    focus: () => {},
    scrollIntoView: () => {},
  };
}

const FIELD_IDS = [
  ["place-name", "name"],
  ["place-province", "province_city"],
  ["place-region", "region"],
  ["place-activity", "activity_type"],
  ["place-cost", "estimated_cost"],
  ["place-duration", "estimated_duration"],
  ["place-rating", "rating"],
  ["place-description", "description"],
  ["place-highlights", "highlights"],
  ["place-image-url", "image_url"],
];

function createHarness(places) {
  const els = {};
  const apiCalls = [];

  const getEl = (id) => {
    if (!els[id]) els[id] = createEl(id);
    return els[id];
  };

  const form = getEl("place-form");
  const checkbox = getEl("place-is-active");
  form.reset = () => {
    FIELD_IDS.forEach(([id]) => {
      getEl(id).value = "";
    });
    checkbox.checked = false;
  };
  form.__entries = () =>
    FIELD_IDS.map(([id, name]) => [name, getEl(id).value]);
  form.querySelectorAll = (selector) => {
    if (selector === "input, select, textarea") {
      return FIELD_IDS.map(([id]) => getEl(id)).concat([checkbox]);
    }
    if (selector === 'input[type="checkbox"]') return [checkbox];
    return [];
  };

  const documentObj = {
    readyState: "complete",
    getElementById: getEl,
    querySelector: () => null,
    querySelectorAll: () => [],
    addEventListener: () => {},
  };

  class FakeFormData {
    constructor(target) {
      this.entries = target && target.__entries ? target.__entries() : [];
    }
    forEach(cb) {
      this.entries.forEach(([key, value]) => cb(value, key));
    }
  }

  const api = {
    get: (url) => {
      apiCalls.push({ method: "get", url });
      return Promise.resolve({
        data: { items: places || [], total: (places || []).length, limit: 100, offset: 0 },
      });
    },
    post: (url, body) => {
      apiCalls.push({ method: "post", url, body });
      return Promise.resolve({ data: { id: 1, ...body } });
    },
    patch: (url, body) => {
      apiCalls.push({ method: "patch", url, body });
      return Promise.resolve({ data: { id: 1, ...body } });
    },
    delete: (url) => {
      apiCalls.push({ method: "delete", url });
      return Promise.resolve({ data: { id: 1 } });
    },
  };

  const bootstrap = {
    Modal: function Modal() {
      return { show: () => {}, hide: () => {} };
    },
  };

  const context = vm.createContext({
    console,
    setTimeout,
    document: documentObj,
    api,
    bootstrap,
    FormData: FakeFormData,
    escapeHtml: (v) => String(v ?? ""),
    formatMoney: (v) => String(v),
    apiCalls,
    admToast: () => {},
    admConfirm: () => Promise.resolve(true),
  });

  vm.runInContext(commonJs, context);
  // common.js tu dinh nghia toast/confirm that voi DOM that; ghi de de test khong can DOM day du.
  vm.runInContext(
    "globalThis.admToast = function () {}; globalThis.admConfirm = function () { return Promise.resolve(true); };",
    context,
  );
  // places.js gọi các hàm trong ../places-api.js; stub trực tiếp để test không cần axios.
  vm.runInContext(
    `
    globalThis.admPlacesApiList = function () { return Promise.resolve(${JSON.stringify(
      places || [],
    )}); };
    globalThis.admPlacesApiCreate = function (payload) { apiCalls.push({ method: "post", url: "/api/v1/admin/places", body: payload }); return Promise.resolve({ id: 1, ...payload }); };
    globalThis.admPlacesApiUpdate = function (id, payload) { apiCalls.push({ method: "patch", url: "/api/v1/admin/places/" + id, body: payload }); return Promise.resolve({ id: id, ...payload }); };
    globalThis.admPlacesApiDelete = function (id) { apiCalls.push({ method: "delete", url: "/api/v1/admin/places/" + id }); return Promise.resolve({ id: id }); };
    `,
    context,
  );

  vm.runInContext(placesJs, context);

  return { els, apiCalls, getEl, context };
}

function fillRequiredFields(getEl) {
  getEl("place-name").value = "Vinpearl Phu Quoc";
  getEl("place-province").value = "Kien Giang";
  getEl("place-region").value = "Nam";
  getEl("place-activity").value = "Nghi duong bien";
  getEl("place-cost").value = "2500000";
  getEl("place-duration").value = "24";
  getEl("place-is-active").checked = true;
}

const tick = () => new Promise((r) => setTimeout(r, 20));

(async () => {
  // 1. Rating hop le -> payload co rating la so thap phan.
  let h = createHarness([]);
  fillRequiredFields(h.getEl);
  h.getEl("place-rating").value = "4.7";
  h.getEl("place-form").dispatch("submit");
  await tick();
  const createCall = h.apiCalls.find((c) => c.method === "post");
  check("create gui len backend", Boolean(createCall), true);
  check("rating gui dien dang so", createCall && createCall.body.rating, 4.7);
  check("rating giu nguyen do chinh xac", createCall && createCall.body.rating === 4.7, true);
  check("cac truong khac giu nguyen", createCall && createCall.body.name, "Vinpearl Phu Quoc");

  // 2. Bo trong rating -> khong gui field rating, backend tu dung mac dinh 4.5.
  h = createHarness([]);
  fillRequiredFields(h.getEl);
  h.getEl("place-rating").value = "";
  h.getEl("place-form").dispatch("submit");
  await tick();
  const blankCall = h.apiCalls.find((c) => c.method === "post");
  check("rating rong van tao duoc", Boolean(blankCall), true);
  check(
    "rating rong khong gui field rating",
    blankCall && Object.prototype.hasOwnProperty.call(blankCall.body, "rating"),
    false,
  );

  // 3. Rating ngoai gioi han 1.0 - 5.0 -> khong gui request.
  h = createHarness([]);
  fillRequiredFields(h.getEl);
  h.getEl("place-rating").value = "6";
  h.getEl("place-form").dispatch("submit");
  await tick();
  check("rating ngoai gioi han bi chan", h.apiCalls.some((c) => c.method === "post"), false);

  // 4. Rating qua gioi han duoi -> cung bi chan.
  h = createHarness([]);
  fillRequiredFields(h.getEl);
  h.getEl("place-rating").value = "0.5";
  h.getEl("place-form").dispatch("submit");
  await tick();
  check("rating duoi gioi han bi chan", h.apiCalls.some((c) => c.method === "post"), false);

  // 5. Che do sua: rating hien tai duoc dien san va gui len khi luu.
  const existing = {
    id: 7,
    name: "Da Lat",
    province_city: "Lam Dong",
    region: "Trung",
    activity_type: "Nghi duong noi",
    estimated_cost: 1000000,
    estimated_duration: 24,
    description: "Mua sao",
    highlights: ["Doi rung"],
    image_url: null,
    rating: 4.2,
    is_active: true,
  };
  h = createHarness([existing]);
  await tick(); // cho loadPlaces() nap danh sach
  h.getEl("place-tbody").dispatch("click", {
    target: {
      closest: (sel) => {
        if (sel === "[data-action]") {
          return {
            dataset: { action: "edit" },
            closest: () => ({ dataset: { id: String(existing.id) } }),
          };
        }
        return { dataset: { id: String(existing.id) } };
      },
    },
  });
  check("truong rating hien khi sua", h.getEl("place-rating-field").hidden, false);
  check("rating cu duoc dien san", String(h.getEl("place-rating").value), "4.2");
  h.getEl("place-rating").value = "3.8";
  h.getEl("place-form").dispatch("submit");
  await tick();
  const patchCall = h.apiCalls.find((c) => c.method === "patch");
  check("sua dia diem gui rating", Boolean(patchCall), true);
  check("rating trong payload sua", patchCall && patchCall.body.rating, 3.8);

  // 6. Che do sua: rating ngoai gioi han -> khong gui request.
  h = createHarness([existing]);
  await tick();
  h.getEl("place-tbody").dispatch("click", {
    target: {
      closest: (sel) => {
        if (sel === "[data-action]") {
          return {
            dataset: { action: "edit" },
            closest: () => ({ dataset: { id: String(existing.id) } }),
          };
        }
        return { dataset: { id: String(existing.id) } };
      },
    },
  });
  h.getEl("place-rating").value = "7";
  h.getEl("place-form").dispatch("submit");
  await tick();
  check("rating ngoai gioi han khi sua bi chan", h.apiCalls.some((c) => c.method === "patch"), false);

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

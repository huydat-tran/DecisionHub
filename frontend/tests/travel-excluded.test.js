// Kiểm thử hiển thị phương án bị loại (Excluded Candidates) cho luồng Travel Recommendation
// Chạy: node frontend/tests/travel-excluded.test.js

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const travelResultsHtml = fs.readFileSync(
  path.join(__dirname, "..", "pages", "travel-results.html"),
  "utf8",
);
const resultCommonJs = fs.readFileSync(
  path.join(__dirname, "..", "js", "pages", "result-common.js"),
  "utf8",
);
const travelResultJs = fs.readFileSync(
  path.join(__dirname, "..", "js", "pages", "travel-result.js"),
  "utf8",
);

const results = [];
function assert(name, condition, detail = "") {
  results.push({ ok: Boolean(condition), name, detail });
}

function createMockElement(id, initialHidden = false) {
  const classes = new Set(initialHidden ? ["d-none"] : []);
  const attrs = {};
  const listeners = {};
  return {
    id,
    value: "",
    textContent: "",
    innerHTML: "",
    className: "",
    disabled: false,
    dataset: {},
    classList: {
      add: (...c) => c.forEach((x) => classes.add(x)),
      remove: (...c) => c.forEach((x) => classes.delete(x)),
      toggle: (c, force) => {
        const shouldAdd = force !== undefined ? Boolean(force) : !classes.has(c);
        if (shouldAdd) classes.add(c);
        else classes.delete(c);
        return shouldAdd;
      },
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
    trigger: (ev, eventObj = {}) => {
      if (listeners[ev]) {
        listeners[ev]({
          preventDefault: () => {},
          target: { closest: () => null },
          ...eventObj,
        });
      }
    },
    focus: () => {},
    scrollIntoView: () => {},
    querySelector: () => null,
    querySelectorAll: () => [],
  };
}

function createTravelHarness(apiPostImpl) {
  const els = {
    "travel-recommend-form": createMockElement("travel-recommend-form", false),
    "travel-max-budget": createMockElement("travel-max-budget", false),
    "travel-duration-select": createMockElement("travel-duration-select", false),
    "travel-preference-select": createMockElement("travel-preference-select", false),
    "travel-limit": createMockElement("travel-limit", false),
    "btn-travel-recommend-submit": createMockElement("btn-travel-recommend-submit", false),
    "btn-travel-recommend-reset": createMockElement("btn-travel-recommend-reset", false),
    "travel-recommend-status": createMockElement("travel-recommend-status", true),

    "results-initial-state": createMockElement("results-initial-state", false),
    "results-loading-state": createMockElement("results-loading-state", true),
    "results-empty-state": createMockElement("results-empty-state", true),
    "results-empty-title": createMockElement("results-empty-title", false),
    "results-empty-desc": createMockElement("results-empty-desc", false),
    "results-error-state": createMockElement("results-error-state", true),
    "results-error-title": createMockElement("results-error-title", false),
    "results-error-desc": createMockElement("results-error-desc", false),
    "results-success-content": createMockElement("results-success-content", true),
    "results-excluded-section": createMockElement("results-excluded-section", true),
    "results-excluded-body": createMockElement("results-excluded-body", false),
    "results-excluded-badge": createMockElement("results-excluded-badge", false),
    "results-excluded-count": createMockElement("results-excluded-count", false),
    "results-excluded-hint": createMockElement("results-excluded-hint", false),

    "btn-results-focus-form": createMockElement("btn-results-focus-form", false),
    "btn-results-adjust-criteria": createMockElement("btn-results-adjust-criteria", false),
    "btn-results-retry-empty": createMockElement("btn-results-retry-empty", false),
    "btn-results-retry-error": createMockElement("btn-results-retry-error", false),
    "btn-results-error-adjust": createMockElement("btn-results-error-adjust", false),

    "results-total": createMockElement("results-total", false),
    "results-valid-hint": createMockElement("results-valid-hint", false),
    "results-top-name": createMockElement("results-top-name", false),
    "results-top-score": createMockElement("results-top-score", false),
    "results-ranking-list": createMockElement("results-ranking-list", false),
    "results-explanation": createMockElement("results-explanation", false),
    "results-explanation-body": createMockElement("results-explanation-body", false),
  };

  els["travel-limit"].value = "5";

  const api = {
    post: (url, body) => apiPostImpl(url, body),
  };

  const domListeners = {};
  const windowObj = {
    matchMedia: () => ({ matches: false }),
  };

  const documentObj = {
    getElementById: (id) => els[id] || null,
    querySelector: () => null,
    querySelectorAll: () => [],
    addEventListener: (ev, fn) => {
      domListeners[ev] = fn;
    },
  };

  const context = vm.createContext({
    window: windowObj,
    document: documentObj,
    api,
    console,
    escapeHtml: (v) =>
      String(v ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;"),
    formatMoney: (v) => Number(v || 0).toLocaleString("vi-VN") + " ₫",
    showToast: () => {},
  });

  vm.runInContext(resultCommonJs, context);
  context.DHResults = windowObj.DHResults;
  vm.runInContext(travelResultJs, context);

  return {
    els,
    triggerDomReady: () => {
      if (domListeners.DOMContentLoaded) domListeners.DOMContentLoaded();
    },
  };
}

async function runTests() {
  // 1. Kiểm tra HTML travel-results.html: #results-excluded-section nằm ngoài #results-success-content
  const successAttrIdx = travelResultsHtml.indexOf('id="results-success-content"');
  const successStart = travelResultsHtml.lastIndexOf("<div", successAttrIdx);
  const excludedStart = travelResultsHtml.indexOf('id="results-excluded-section"');
  const htmlBetween = travelResultsHtml.slice(successStart, excludedStart);
  const openDivs = (htmlBetween.match(/<div\b/g) || []).length;
  const closeDivs = (htmlBetween.match(/<\/div>/g) || []).length;
  assert(
    "HTML structure: #results-excluded-section nằm ngoài #results-success-content",
    successStart !== -1 && excludedStart > successStart && openDivs === closeDivs,
    `openDivs=${openDivs}, closeDivs=${closeDivs}`,
  );

  // 2. Success với 0 phương án bị loại: khu vực bị loại vẫn hiển thị thông báo không có vi phạm
  {
    const { els, triggerDomReady } = createTravelHarness(async () => ({
      success: true,
      message: "OK",
      data: {
        items: [
          {
            destination_id: 1,
            name: "Phố cổ Hội An",
            estimated_cost: 500000,
            estimated_duration: 8,
            region: "Trung",
            activity_type: "Văn hóa lịch sử",
            total_score: 82.5,
            rank: 1,
            criteria_scores: { estimated_cost: 80, estimated_duration: 85, activities: 82 },
            reasons: ["Chi phí hợp lý"],
          },
        ],
        excluded_items: [],
      },
    }));

    triggerDomReady();
    assert(
      "Initial state: #results-excluded-section đang ẩn trước khi submit",
      els["results-excluded-section"].classList.contains("d-none") &&
        !els["results-initial-state"].classList.contains("d-none"),
    );

    els["travel-recommend-form"].trigger("submit");
    await new Promise((r) => setTimeout(r, 10));

    assert(
      "Success (0 excluded): #results-excluded-section được hiển thị",
      !els["results-excluded-section"].classList.contains("d-none"),
    );
    assert(
      "Success (0 excluded): #results-excluded-count = 0 & badge = '0 phương án'",
      els["results-excluded-count"].textContent === "0" &&
        els["results-excluded-badge"].textContent === "0 phương án",
    );
    assert(
      "Success (0 excluded): hiển thị thông báo không có phương án vi phạm",
      els["results-excluded-body"].innerHTML.includes("không có phương án nào bị loại"),
    );
    assert(
      "Success: mục Điểm cần lưu ý có nội dung (không bị trống)",
      els["results-explanation-body"].innerHTML.includes("Điểm cần lưu ý") &&
        els["results-explanation-body"].innerHTML.includes("cân bằng nhất"),
    );
  }

  // 3. Success với phương án bị loại & Empty (all excluded)
  {
    let callCount = 0;
    const { els, triggerDomReady } = createTravelHarness(async () => {
      callCount += 1;
      if (callCount === 1) {
        return {
          success: true,
          message: "OK",
          data: {
            items: [
              {
                destination_id: 4,
                name: "Chợ nổi Cái Răng",
                estimated_cost: 250000,
                estimated_duration: 4,
                region: "Tây Nam Bộ",
                activity_type: "Sinh thái sông nước",
                total_score: 75,
                rank: 1,
                criteria_scores: { estimated_cost: 90, estimated_duration: 80, activities: 55 },
                reasons: ["Chi phí thấp"],
              },
            ],
            excluded_items: [
              {
                id: 2,
                name: "Vịnh Hạ Long",
                status: "excluded",
                is_excluded: true,
                exclusion_reason: "Chi phí 650.000đ vượt quá ngân sách tối đa 300.000đ.",
                exclusion_reasons: ["Chi phí 650.000đ vượt quá ngân sách tối đa 300.000đ."],
              },
            ],
          },
        };
      }
      return {
        success: true,
        message: "Không có địa điểm phù hợp",
        data: {
          items: [],
          excluded_items: [
            {
              id: 2,
              name: "Vịnh Hạ Long",
              status: "excluded",
              is_excluded: true,
              exclusion_reason: "Chi phí 650.000đ vượt quá ngân sách tối đa 100.000đ.",
              exclusion_reasons: ["Chi phí 650.000đ vượt quá ngân sách tối đa 100.000đ."],
            },
            {
              id: 4,
              name: "Chợ nổi Cái Răng",
              status: "excluded",
              is_excluded: true,
              exclusion_reason: "Chi phí 250.000đ vượt quá ngân sách tối đa 100.000đ.",
              exclusion_reasons: ["Chi phí 250.000đ vượt quá ngân sách tối đa 100.000đ."],
            },
          ],
        },
      };
    });

    triggerDomReady();
    els["travel-recommend-form"].trigger("submit");
    await new Promise((r) => setTimeout(r, 10));

    assert(
      "Success (with excluded): #results-excluded-section hiển thị bảng phương án bị loại",
      !els["results-excluded-section"].classList.contains("d-none") &&
        els["results-excluded-body"].innerHTML.includes("Vịnh Hạ Long") &&
        els["results-excluded-body"].innerHTML.includes("vượt quá ngân sách tối đa 300.000đ"),
    );
    assert(
      "Success (with excluded): status banner thông báo số phương án bị loại",
      els["travel-recommend-status"].innerHTML.includes("đã loại <strong>1</strong> điểm đến"),
    );

    els["travel-recommend-form"].trigger("submit");
    await new Promise((r) => setTimeout(r, 10));

    assert(
      "Empty (all excluded): #results-success-content bị ẩn, #results-empty-state và #results-excluded-section đều hiển thị",
      els["results-success-content"].classList.contains("d-none") &&
        !els["results-empty-state"].classList.contains("d-none") &&
        !els["results-excluded-section"].classList.contains("d-none"),
    );
    assert(
      "Empty (all excluded): render đầy đủ danh sách bị loại trong #results-excluded-body",
      els["results-excluded-body"].innerHTML.includes("Vịnh Hạ Long") &&
        els["results-excluded-body"].innerHTML.includes("Chợ nổi Cái Răng") &&
        els["results-excluded-badge"].textContent === "2 phương án",
    );
  }

  // 4. Empty với 0 excluded -> ẩn #results-excluded-section
  {
    const { els, triggerDomReady } = createTravelHarness(async () => ({
      success: true,
      message: "Empty",
      data: { items: [], excluded_items: [] },
    }));
    triggerDomReady();
    els["travel-recommend-form"].trigger("submit");
    await new Promise((r) => setTimeout(r, 10));

    assert(
      "Empty (0 excluded): #results-excluded-section được ẩn",
      els["results-excluded-section"].classList.contains("d-none") &&
        !els["results-empty-state"].classList.contains("d-none"),
    );
  }

  let failed = 0;
  results.forEach((r) => {
    console.log(`${r.ok ? "PASS" : "FAIL"} - ${r.name}${r.detail ? ` (${r.detail})` : ""}`);
    if (!r.ok) failed += 1;
  });

  if (failed > 0) {
    process.exitCode = 1;
  }
}

runTests();

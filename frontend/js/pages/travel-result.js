// =============================================================================
// Module: Travel Recommendation (Đề xuất du lịch thông minh WSM)
// Quản lý trọn vẹn vòng đời giao diện Form & Kết quả:
//   Initial -> Loading -> Success | Empty | Error (kèm Retry & Chống gửi trùng)
// =============================================================================

(function (global) {
  "use strict";

  // ── Mapping cấu hình ───────────────────────────────────────────────────────
  const DURATION_RANGE_MAP = {
    "1": { min: null, max: 12 },      // Đi trong ngày (<= 12 giờ)
    "2-3": { min: 24, max: 48 },      // 2 - 3 ngày (24 - 48 giờ)
    "4-5": { min: 48.1, max: null },  // 4 - 5 ngày (> 48 giờ)
    "all": { min: null, max: null },
  };

  const REGION_MAP = {
    "bac": "Bắc",
    "trung": "Trung",
    "nam": "Nam",
    "tay-nguyen": "Tây Nguyên",
    "tay-nam-bo": "Tây Nam Bộ",
    "all": null,
  };

  const PREF_MAP = {
    "bien": ["biển", "nghỉ dưỡng biển", "du thuyền"],
    "thien-nhien": ["thiên nhiên", "khám phá", "sinh thái"],
    "van-hoa": ["văn hóa", "lịch sử", "di sản"],
    "giai-tri": ["vui chơi", "giải trí", "check-in"],
    "chua-lanh": ["nghỉ dưỡng", "chữa lành", "chăm sóc"],
    "all": [],
  };

  const DEFAULT_IMAGE = "../assets/images/travel/halong.jpg";

  // ── DOM Elements ───────────────────────────────────────────────────────────
  const form = document.getElementById("travel-recommend-form");
  if (!form) return;

  const budgetInput = document.getElementById("travel-max-budget");
  const budgetChips = document.querySelectorAll("#chip-travel-budgets .dh-chip");
  const regionChips = document.querySelectorAll("#chip-travel-regions .dh-chip");
  const durationSelect = document.getElementById("travel-duration-select");
  const preferenceSelect = document.getElementById("travel-preference-select");
  const limitInput = document.getElementById("travel-limit");
  const submitBtn = document.getElementById("btn-travel-recommend-submit");
  const resetBtn = document.getElementById("btn-travel-recommend-reset");
  const statusBox = document.getElementById("travel-recommend-status");

  // State containers
  const initialStateEl = document.getElementById("results-initial-state");
  const loadingStateEl = document.getElementById("results-loading-state");
  const emptyStateEl = document.getElementById("results-empty-state");
  const emptyTitleEl = document.getElementById("results-empty-title");
  const emptyDescEl = document.getElementById("results-empty-desc");
  const errorStateEl = document.getElementById("results-error-state");
  const errorTitleEl = document.getElementById("results-error-title");
  const errorDescEl = document.getElementById("results-error-desc");
  const successContentEl = document.getElementById("results-success-content");
  const excludedSectionEl = document.getElementById("results-excluded-section");

  // Interactive buttons
  const btnFocusForm = document.getElementById("btn-results-focus-form");
  const btnAdjustCriteria = document.getElementById("btn-results-adjust-criteria");
  const btnRetryEmpty = document.getElementById("btn-results-retry-empty");
  const btnRetryError = document.getElementById("btn-results-retry-error");
  const btnErrorAdjust = document.getElementById("btn-results-error-adjust");

  // Summary elements
  const resultsTotalEl = document.getElementById("results-total");
  const resultsTopNameEl = document.getElementById("results-top-name");
  const resultsTopScoreEl = document.getElementById("results-top-score");
  const resultsExcludedCountEl = document.getElementById("results-excluded-count");

  // ── UI State ───────────────────────────────────────────────────────────────
  const state = {
    view: "initial", // "initial" | "loading" | "success" | "empty" | "error"
    isSubmitting: false,
    requestSeq: 0,
    region: "all",
    budgetMax: null,
    duration: "all",
    preference: "all",
    limit: 5,
  };

  // ── Helper an toàn ─────────────────────────────────────────────────────────
  function safe(val) {
    if (typeof escapeHtml === "function") return escapeHtml(val);
    if (val === null || val === undefined) return "";
    return String(val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function fmtMoney(amount) {
    if (typeof formatMoney === "function") return formatMoney(amount);
    return Number(amount || 0).toLocaleString("vi-VN") + " ₫";
  }

  // ── Hiển thị thanh thông báo form ──────────────────────────────────────────
  function showStatus(html, type = "info") {
    if (!statusBox) return;
    const alertClass =
      type === "error" ? "danger" : type === "warning" ? "warning" : type === "success" ? "success" : "info";
    statusBox.className = `travel-form-status mt-3 alert alert-${alertClass} py-2 px-3`;
    statusBox.innerHTML = html;
    statusBox.classList.remove("d-none");
  }

  function clearStatus() {
    if (statusBox) {
      statusBox.classList.add("d-none");
      statusBox.className = "travel-form-status d-none mt-3";
      statusBox.innerHTML = "";
    }
  }

  // ── Chuyển đổi View kết quả ────────────────────────────────────────────────
  function switchResultsView(mode, opts = {}) {
    state.view = mode;
    const isInit = mode === "initial";
    const isLoading = mode === "loading";
    const isEmpty = mode === "empty";
    const isError = mode === "error";
    const isSuccess = mode === "success";
    const showExcluded = Boolean(opts.showExcluded);

    if (initialStateEl) initialStateEl.classList.toggle("d-none", !isInit);
    if (loadingStateEl) {
      loadingStateEl.classList.toggle("d-none", !isLoading);
      loadingStateEl.setAttribute("aria-busy", String(isLoading));
    }
    if (emptyStateEl) emptyStateEl.classList.toggle("d-none", !isEmpty);
    if (errorStateEl) errorStateEl.classList.toggle("d-none", !isError);
    if (successContentEl) successContentEl.classList.toggle("d-none", !isSuccess);

    if (excludedSectionEl) {
      excludedSectionEl.classList.toggle(
        "d-none",
        !(isSuccess || (isEmpty && showExcluded)),
      );
    }

    if (isLoading) {
      const rankingListEl = document.getElementById("results-ranking-list");
      const explanationBodyEl = document.getElementById("results-explanation-body");
      if (rankingListEl) rankingListEl.innerHTML = "";
      if (explanationBodyEl) explanationBodyEl.innerHTML = "";
      if (resultsTotalEl) resultsTotalEl.textContent = "–";
      if (resultsTopNameEl) resultsTopNameEl.textContent = "–";
      if (resultsTopScoreEl) resultsTopScoreEl.textContent = "";
      if (resultsExcludedCountEl) resultsExcludedCountEl.textContent = "0";
    }
  }

  function setFormLoading(loading) {
    state.isSubmitting = loading;
    if (submitBtn) {
      submitBtn.disabled = loading;
      submitBtn.innerHTML = loading
        ? '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Đang phân tích...'
        : "✈ Gợi ý điểm đến";
    }
    if (resetBtn) resetBtn.disabled = loading;
  }

  // ── Build Payload ──────────────────────────────────────────────────────────
  function buildPayload() {
    const lim = limitInput ? parseInt(limitInput.value, 10) : 5;
    const finalLimit = Number.isInteger(lim) && lim >= 1 && lim <= 20 ? lim : 5;

    const payload = { limit: finalLimit };

    if (state.budgetMax !== null && state.budgetMax >= 0) {
      payload.budget_max = state.budgetMax;
    }

    const durRange = DURATION_RANGE_MAP[state.duration];
    if (durRange) {
      if (durRange.min !== null && durRange.min !== undefined) {
        payload.min_duration = durRange.min;
      }
      if (durRange.max !== null && durRange.max !== undefined) {
        payload.max_duration = durRange.max;
      }
    }

    const reg = REGION_MAP[state.region];
    if (reg) {
      payload.region = reg;
    }

    const acts = PREF_MAP[state.preference] || [];
    if (acts.length > 0) {
      payload.preferred_activities = acts;
    }

    return payload;
  }

  // ── Chuyển đổi dữ liệu API sang định dạng DHResults ─────────────────────────
  function formatApiResults(rawItems, weightsMap) {
    const weights = weightsMap || {
      estimated_cost: 0.4,
      estimated_duration: 0.3,
      activities: 0.3,
    };

    const criteriaList = [
      { key: "estimated_cost", label: "Chi phí tham khảo", weight: weights.estimated_cost ?? 0.4 },
      { key: "estimated_duration", label: "Thời lượng trải nghiệm", weight: weights.estimated_duration ?? 0.3 },
      { key: "activities", label: "Hoạt động & Trải nghiệm", weight: weights.activities ?? 0.3 },
    ];

    const results = rawItems.map((item, index) => {
      const rank = item.rank || index + 1;
      const scoreVal = Number(item.total_score ?? item.score ?? 0);
      const destId = item.destination_id || item.id || index + 1;
      const imageSrc = item.image_url || DEFAULT_IMAGE;
      const reasons = Array.isArray(item.reasons) ? item.reasons : [];
      const highlights = Array.isArray(item.highlights) ? item.highlights : [];

      const cScores = item.criteria_scores || {};
      const cDetails = item.criteria_details || {};

      const details = {};
      criteriaList.forEach((c) => {
        const k = c.key;
        const rawDet = cDetails[k] || {};
        const sVal =
          rawDet.normalized_score !== undefined
            ? rawDet.normalized_score
            : cScores[k] !== undefined
              ? cScores[k]
              : null;
        const wVal = rawDet.weight !== undefined ? rawDet.weight : c.weight;
        const contrib =
          rawDet.contribution !== undefined
            ? rawDet.contribution
            : sVal !== null
              ? Math.round(wVal * sVal * 100) / 100
              : 0;

        details[k] = {
          label: c.label,
          normalized_score: sVal !== null ? Number(sVal) : null,
          weight: Number(wVal),
          contribution: Number(contrib),
        };
      });

      const isTop = rank === 1;
      const costScore = details.estimated_cost ? details.estimated_cost.normalized_score : null;
      const durScore = details.estimated_duration ? details.estimated_duration.normalized_score : null;
      const actScore = details.activities ? details.activities.normalized_score : null;

      const cons = [];
      if (costScore !== null && costScore < 60 && item.estimated_cost > 0) {
        cons.push(
          state.budgetMax !== null && state.budgetMax > 0
            ? `Chi phí ${fmtMoney(item.estimated_cost)} tiệm cận ngân sách tối đa (${fmtMoney(state.budgetMax)})`
            : `Chi phí tham khảo (${fmtMoney(item.estimated_cost)}) cao hơn mặt bằng các lựa chọn khác`,
        );
      }
      if (durScore !== null && durScore < 60 && item.estimated_duration > 0) {
        cons.push(
          `Thời lượng trải nghiệm (${item.estimated_duration} giờ) dài hơn các điểm đến ngắn ngày`,
        );
      } else if (item.estimated_duration && item.estimated_duration >= 24) {
        cons.push(
          `Cần sắp xếp quỹ thời gian từ ${item.estimated_duration} giờ trở lên cho chuyến đi`,
        );
      }
      if (actScore !== null && actScore < 60) {
        cons.push(
          state.preference && state.preference !== "all"
            ? "Mức độ khớp với sở thích đã chọn ở mức trung bình"
            : "Số lượng hoạt động nổi bật ít hơn một số điểm đến khác",
        );
      }
      if (cons.length === 0) {
        cons.push(
          isTop
            ? "Là lựa chọn cân bằng nhất giữa chi phí, thời lượng và trải nghiệm"
            : "Điểm tổng hợp WSM thấp hơn điểm đến đứng đầu",
        );
      }

      return {
        id: destId,
        destination_id: destId,
        name: item.name || "Điểm đến du lịch",
        image: imageSrc,
        score: scoreVal,
        total_score: scoreVal,
        rank: rank,
        ranking: rank,
        criteria: cScores,
        criteria_details: details,
        estimated_cost: item.estimated_cost,
        estimated_duration: item.estimated_duration,
        region: item.region,
        province_city: item.province_city,
        activity_type: item.activity_type,
        highlights: highlights,
        reasons: reasons,
        explanation:
          item.description ||
          (reasons.length
            ? reasons.join(". ")
            : `Điểm đến xếp thứ ${rank} với tổng điểm WSM là ${scoreVal.toFixed(1)}/100.`),
        advantages: highlights.length ? highlights : reasons,
        disadvantages: cons.slice(0, 2),
      };
    });

    return { results, criteriaList };
  }

  // ── Gọi API Gợi ý ──────────────────────────────────────────────────────────
  async function fetchRecommend() {
    if (state.isSubmitting) return;

    const currentSeq = ++state.requestSeq;
    setFormLoading(true);
    clearStatus();
    switchResultsView("loading");

    const payload = buildPayload();

    try {
      const response = await api.post("/api/v1/travel/recommend", payload, {
        authMode: "optional",
      });
      if (currentSeq !== state.requestSeq) return;

      const data = response && response.data ? response.data : response;
      const rawItems = data && Array.isArray(data.items) ? data.items : [];
      const excludedItems = data && Array.isArray(data.excluded_items) ? data.excluded_items : [];
      const weights = data && data.scoring && data.scoring.weights ? data.scoring.weights : null;
      const backendMessage = response.message || (data && data.message) || "";

      const { results, criteriaList } = formatApiResults(rawItems, weights);

      // Trường hợp không có điểm đến nào phù hợp (Empty State)
      if (results.length === 0) {
        const hasExcluded = excludedItems.length > 0;
        if (emptyTitleEl) {
          emptyTitleEl.textContent = "Không tìm thấy điểm đến phù hợp với tiêu chí hiện tại.";
        }
        if (emptyDescEl) {
          emptyDescEl.textContent = hasExcluded
            ? `Tất cả ${excludedItems.length} địa điểm đều không đạt điều kiện lọc (ngân sách, thời lượng hoặc vùng miền). Hãy thử nới rộng điều kiện tìm kiếm.`
            : "Hãy thử tăng ngân sách tối đa hoặc nới thời lượng chuyến đi.";
        }

        if (typeof DHResults !== "undefined" && typeof DHResults.renderExcludedCandidates === "function") {
          DHResults.renderExcludedCandidates(hasExcluded ? excludedItems : []);
        }

        switchResultsView("empty", { showExcluded: hasExcluded });
        showStatus(
          `<strong>Không có điểm đến phù hợp:</strong> Chưa có phương án nào thỏa mãn các điều kiện lọc. Hãy thử tăng ngân sách hoặc nới thời lượng.`,
          "warning",
        );
        return;
      }

      // Trường hợp thành công và có kết quả (Success State)
      switchResultsView("success");

      if (typeof DHResults !== "undefined" && typeof DHResults.initResultsPage === "function") {
        DHResults.initResultsPage({
          results: results,
          criteria: criteriaList,
          excluded: excludedItems,
          message: backendMessage,
        });
      }

      const topItem = results[0];
      if (resultsTotalEl) resultsTotalEl.textContent = String(results.length);
      if (resultsTopNameEl) resultsTopNameEl.textContent = topItem.name;
      if (resultsTopScoreEl) {
        resultsTopScoreEl.textContent = `${Number(topItem.score).toFixed(1)}/100 điểm (WSM)`;
      }
      if (resultsExcludedCountEl) {
        resultsExcludedCountEl.textContent = String(excludedItems.length);
      }

      const excludedNotice =
        excludedItems.length > 0
          ? ` (đã loại <strong>${excludedItems.length}</strong> điểm đến không đạt điều kiện bắt buộc)`
          : "";

      showStatus(
        `✓ Đã tìm thấy <strong>${results.length}</strong> điểm đến tối ưu nhất${excludedNotice}. Đề xuất số 1: <strong>${safe(topItem.name)}</strong> (${Number(topItem.score).toFixed(1)}/100 điểm WSM).`,
        "success",
      );
      if (typeof showToast === "function") {
        showToast(`Đã đề xuất ${results.length} điểm đến phù hợp!`, "success");
      }
    } catch (err) {
      if (currentSeq !== state.requestSeq) return;
      switchResultsView("error");
      if (errorDescEl) {
        errorDescEl.textContent = err.message || "Đã xảy ra lỗi khi kết nối máy chủ. Vui lòng thử lại.";
      }
      showStatus(`<strong>Lỗi:</strong> ${safe(err.message || "Không thể kết nối backend.")}`, "error");
      if (typeof showToast === "function") {
        showToast(err.message || "Không thể kết nối backend.", "error");
      }
    } finally {
      setFormLoading(false);
    }
  }

  // ── Reset Form ─────────────────────────────────────────────────────────────
  function resetForm() {
    state.region = "all";
    state.budgetMax = null;
    state.duration = "all";
    state.preference = "all";
    state.limit = 5;

    if (budgetInput) budgetInput.value = "";
    if (durationSelect) durationSelect.value = "all";
    if (preferenceSelect) preferenceSelect.value = "all";
    if (limitInput) limitInput.value = "5";

    regionChips.forEach((c) => c.classList.toggle("active", c.dataset.region === "all"));
    budgetChips.forEach((c) => c.classList.toggle("active", c.dataset.budget === "all"));

    clearStatus();
    switchResultsView("initial");
    if (typeof showToast === "function") showToast("Đã đặt lại bộ lọc", "info");
  }

  function focusForm() {
    const target = budgetInput || form;
    if (target) {
      target.scrollIntoView({ behavior: "smooth", block: "center" });
      if (typeof target.focus === "function") target.focus();
    }
  }

  // ── Đăng ký sự kiện ────────────────────────────────────────────────────────
  function initEvents() {
    // 1. Chip vùng miền
    regionChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        regionChips.forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
        state.region = chip.dataset.region || "all";
      });
    });

    // 2. Chip ngân sách nhanh
    budgetChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        budgetChips.forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
        const val = chip.dataset.budget;
        state.budgetMax = val && val !== "all" ? Number(val) : null;
        if (budgetInput) {
          budgetInput.value = state.budgetMax !== null ? String(state.budgetMax) : "";
        }
      });
    });

    // 3. Input ngân sách thủ công
    if (budgetInput) {
      budgetInput.addEventListener("input", (e) => {
        const val = e.target.value.trim();
        state.budgetMax = val !== "" && !isNaN(val) ? Number(val) : null;
        budgetChips.forEach((c) => c.classList.toggle("active", !val && c.dataset.budget === "all"));
      });
    }

    // 4. Select thời lượng
    if (durationSelect) {
      durationSelect.addEventListener("change", (e) => {
        state.duration = e.target.value;
      });
    }

    // 5. Select sở thích
    if (preferenceSelect) {
      preferenceSelect.addEventListener("change", (e) => {
        state.preference = e.target.value;
      });
    }

    // 6. Form submit & reset
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      fetchRecommend();
    });

    if (resetBtn) resetBtn.addEventListener("click", resetForm);

    // 7. Nút điều hướng / Thử lại
    if (btnFocusForm) btnFocusForm.addEventListener("click", focusForm);
    if (btnAdjustCriteria) btnAdjustCriteria.addEventListener("click", focusForm);
    if (btnErrorAdjust) btnErrorAdjust.addEventListener("click", focusForm);
    if (btnRetryEmpty) btnRetryEmpty.addEventListener("click", fetchRecommend);
    if (btnRetryError) btnRetryError.addEventListener("click", fetchRecommend);
  }

  // ── Khởi tạo ───────────────────────────────────────────────────────────────
  document.addEventListener("DOMContentLoaded", () => {
    initEvents();

    if (typeof DHResults !== "undefined" && typeof DHResults.initSidebar === "function") {
      DHResults.initSidebar();
    }

    // Mặc định khi mở trang chưa submit form: hiển thị trạng thái chờ nhập tiêu chí
    switchResultsView("initial");
  });
})(window);

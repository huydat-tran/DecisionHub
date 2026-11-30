// =============================================================================
// Trang Khám phá du lịch (Travel Catalog & Quick Filter)
// - Tải danh sách điểm đến du lịch từ API GET /api/v1/travel
// - Lọc nhanh client-side theo từ khóa, vùng miền và sắp xếp chi phí / thời lượng
// - Xem thông tin chi tiết điểm đến qua Modal #detail_travel
// =============================================================================

(function () {
  "use strict";

  const DEFAULT_IMAGE = "../assets/images/travel/halong.jpg";

  // ── DOM Elements ───────────────────────────────────────────────────────────
  const searchInput = document.getElementById("travel-catalog-search");
  const regionChips = document.querySelectorAll("#chip-catalog-regions .dh-chip");
  const sortSelect = document.getElementById("travel-catalog-sort");
  const countEl = document.getElementById("travel-catalog-count");

  const loadingEl = document.getElementById("travel-loading");
  const emptyEl = document.getElementById("travel-empty");
  const errorEl = document.getElementById("travel-error");
  const errorMessageEl = document.getElementById("travel-error-message");
  const btnRetryEl = document.getElementById("btn-travel-retry");
  const btnEmptyResetEl = document.getElementById("btn-travel-empty-reset");

  const gridEl = document.getElementById("travel-catalog-grid");

  // Modal chi tiết
  const modalEl = document.getElementById("detail_travel");
  const btnCloseModal = document.getElementById("btnCloseTravelDetail");

  // ── State ──────────────────────────────────────────────────────────────────
  let allPlaces = [];
  let filterState = {
    keyword: "",
    region: "all",
    sortBy: "default",
  };

  // ── Helpers ────────────────────────────────────────────────────────────────
  function esc(str) {
    if (typeof escapeHtml === "function") return escapeHtml(str);
    if (str === null || str === undefined) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function fmtVnd(amount) {
    if (typeof formatMoney === "function") return formatMoney(amount);
    return Number(amount || 0).toLocaleString("vi-VN") + " ₫";
  }

  function setViewState(mode) {
    if (loadingEl) loadingEl.classList.toggle("d-none", mode !== "loading");
    if (emptyEl) emptyEl.classList.toggle("d-none", mode !== "empty");
    if (errorEl) errorEl.classList.toggle("d-none", mode !== "error");
    if (gridEl) gridEl.classList.toggle("d-none", mode !== "success");
  }

  // ── Render Destination Cards ───────────────────────────────────────────────
  function renderCard(item) {
    const idVal = esc(item.id || item.destination_id);
    const name = esc(item.name || "Điểm đến");
    const province = esc(item.province_city || "");
    const region = esc(item.region || "");
    const costStr = fmtVnd(item.estimated_cost);
    const duration = esc(String(item.estimated_duration ?? "0"));
    const rating = item.rating != null ? Number(item.rating).toFixed(1) : "4.5";
    const activity = esc(item.activity_type || "Trải nghiệm");
    const desc = esc(item.description || "");
    const imgSrc = esc(item.image_url || DEFAULT_IMAGE);

    const rawHighlights = Array.isArray(item.highlights)
      ? item.highlights
      : typeof item.highlights === "string"
        ? item.highlights.split(",")
        : [];
    const highlights = rawHighlights
      .slice(0, 3)
      .map((h) => `<span class="travel-tag-pill">${esc(String(h).trim())}</span>`)
      .join("");

    return `
      <div class="col-12 col-md-6 col-xl-4">
        <article class="travel-item-card" aria-label="${name}">
          <div class="travel-card-media">
            <img src="${imgSrc}" alt="${name}" class="travel-card-img" loading="lazy"
                 onerror="this.onerror=null;this.src='${DEFAULT_IMAGE}'">
            <span class="travel-floating-badge">★ ${rating}</span>
            <span class="travel-region-pill">${region}</span>
          </div>

          <div class="travel-card-body p-3 d-flex flex-column flex-grow-1">
            <h3 class="travel-card-title mb-1 fw-bold" style="font-size:16px;">${name}</h3>
            <div class="travel-card-location text-muted mb-2" style="font-size:12px;">
              <span>📍</span> <span>${province}</span> · <span>${activity}</span>
            </div>

            <!-- Ngân sách & thời lượng -->
            <div class="travel-card-specs p-2 rounded mb-2 bg-light d-flex justify-content-between align-items-center" style="font-size:12px;">
              <div>
                <span class="text-muted d-block" style="font-size:10px;">Chi phí tham khảo</span>
                <strong class="text-success">${costStr}</strong>
              </div>
              <div class="text-end">
                <span class="text-muted d-block" style="font-size:10px;">Thời lượng</span>
                <strong>⏱️ ${duration} giờ</strong>
              </div>
            </div>

            <!-- Highlights -->
            ${highlights ? `<div class="travel-tags-wrap mb-2">${highlights}</div>` : ""}

            <!-- Mô tả ngắn -->
            ${desc ? `<p class="travel-card-desc mb-3">${desc}</p>` : ""}

            <div class="travel-card-footer mt-auto pt-2 border-top d-flex align-items-center justify-content-between">
              <span class="badge bg-light text-secondary border" style="font-size:11px;">${activity}</span>
              <button
                type="button"
                class="dh-btn dh-btn-xs dh-btn-outline"
                data-action="detail"
                data-id="${idVal}"
              >
                Xem chi tiết
              </button>
            </div>
          </div>
        </article>
      </div>`;
  }

  // ── Lọc và Sắp xếp danh sách ──────────────────────────────────────────────
  function applyFilterAndSort() {
    let list = [...allPlaces];

    // 1. Lọc theo vùng miền
    if (filterState.region && filterState.region !== "all") {
      const regLower = filterState.region.toLowerCase();
      list = list.filter((p) => {
        const pReg = String(p.region || "").toLowerCase();
        return pReg.includes(regLower);
      });
    }

    // 2. Lọc theo từ khóa tìm kiếm
    if (filterState.keyword) {
      const kw = filterState.keyword.toLowerCase();
      list = list.filter((p) => {
        const name = String(p.name || "").toLowerCase();
        const prov = String(p.province_city || "").toLowerCase();
        const act = String(p.activity_type || "").toLowerCase();
        const desc = String(p.description || "").toLowerCase();
        const hl = Array.isArray(p.highlights)
          ? p.highlights.join(" ").toLowerCase()
          : String(p.highlights || "").toLowerCase();
        return (
          name.includes(kw) ||
          prov.includes(kw) ||
          act.includes(kw) ||
          desc.includes(kw) ||
          hl.includes(kw)
        );
      });
    }

    // 3. Sắp xếp
    if (filterState.sortBy === "cost-asc") {
      list.sort((a, b) => (a.estimated_cost ?? 0) - (b.estimated_cost ?? 0));
    } else if (filterState.sortBy === "cost-desc") {
      list.sort((a, b) => (b.estimated_cost ?? 0) - (a.estimated_cost ?? 0));
    } else if (filterState.sortBy === "rating-desc") {
      list.sort((a, b) => (b.rating ?? 0) - (a.rating ?? 0));
    } else if (filterState.sortBy === "duration-asc") {
      list.sort((a, b) => (a.estimated_duration ?? 0) - (b.estimated_duration ?? 0));
    }

    // Render ra giao diện
    if (!list.length) {
      setViewState("empty");
      if (countEl) countEl.textContent = "Không tìm thấy điểm đến phù hợp";
      return;
    }

    setViewState("success");
    if (countEl) countEl.textContent = `Hiển thị ${list.length} / ${allPlaces.length} điểm đến du lịch`;
    if (gridEl) {
      gridEl.innerHTML = list.map(renderCard).join("");
    }
  }

  // ── Xem chi tiết Modal ─────────────────────────────────────────────────────
  function openDetailModal(id) {
    if (!modalEl) return;
    const item = allPlaces.find(
      (p) => String(p.id) === String(id) || String(p.destination_id) === String(id),
    );
    if (!item) return;

    const imgEl = document.getElementById("detailTravelImage");
    const regEl = document.getElementById("detailTravelRegion");
    const priceEl = document.getElementById("detailTravelPrice");
    const durEl = document.getElementById("detailTravelDuration");
    const titleEl = document.getElementById("detailTravelTitle");
    const locEl = document.getElementById("detailTravelLocation");
    const actEl = document.getElementById("detailTravelActivity");
    const descEl = document.getElementById("detailTravelDesc");
    const hlListEl = document.getElementById("detailHighlightsList");
    const ratingEl = document.getElementById("detailTravelRating");

    if (imgEl) {
      imgEl.src = item.image_url || DEFAULT_IMAGE;
      imgEl.alt = item.name || "Chi tiết điểm đến";
    }
    if (regEl) regEl.textContent = item.region || "Điểm đến";
    if (priceEl) priceEl.textContent = fmtVnd(item.estimated_cost);
    if (durEl) durEl.textContent = `⏱️ ${item.estimated_duration ?? 0} giờ`;
    if (titleEl) titleEl.textContent = item.name || "";
    if (locEl) locEl.textContent = item.province_city || "";
    if (actEl) actEl.textContent = item.activity_type || "Trải nghiệm";
    if (descEl) descEl.textContent = item.description || "Chưa có mô tả chi tiết cho điểm đến này.";
    if (ratingEl) ratingEl.textContent = item.rating != null ? Number(item.rating).toFixed(1) : "4.5";

    const rawHl = Array.isArray(item.highlights)
      ? item.highlights
      : typeof item.highlights === "string"
        ? item.highlights.split(",")
        : [];
    if (hlListEl) {
      hlListEl.innerHTML = rawHl.length
        ? rawHl
            .map((h) => `<span class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 py-1 px-2">${esc(String(h).trim())}</span>`)
            .join("")
        : `<span class="text-muted" style="font-size:12px;">Đang cập nhật hoạt động nổi bật</span>`;
    }

    modalEl.classList.add("active");
    modalEl.setAttribute("aria-hidden", "false");
  }

  function closeDetailModal() {
    if (!modalEl) return;
    modalEl.classList.remove("active");
    modalEl.setAttribute("aria-hidden", "true");
  }

  // ── Tải danh sách điểm đến từ API ─────────────────────────────────────────
  async function loadTravelCatalog() {
    setViewState("loading");
    if (countEl) countEl.textContent = "Đang tải danh sách điểm đến...";

    try {
      let data = null;
      // Thử gọi GET /api/v1/travel trước
      try {
        const res = await api.get("/api/v1/travel");
        data = res && res.data ? res.data : res;
      } catch (err) {
        // Fallback sang POST /api/v1/travel/recommend với limit lớn
        const resRec = await api.post("/api/v1/travel/recommend", { limit: 50 });
        const d = resRec && resRec.data ? resRec.data : resRec;
        data = d && Array.isArray(d.items) ? d.items : [];
      }

      allPlaces = Array.isArray(data) ? data : [];
      applyFilterAndSort();
    } catch (err) {
      setViewState("error");
      if (errorMessageEl) {
        errorMessageEl.textContent = err.message || "Không thể kết nối máy chủ. Vui lòng thử lại.";
      }
      if (countEl) countEl.textContent = "Lỗi tải dữ liệu";
    }
  }

  // ── Đăng ký sự kiện ────────────────────────────────────────────────────────
  function initEvents() {
    // 1. Tìm kiếm nhanh
    if (searchInput) {
      searchInput.addEventListener("input", (e) => {
        filterState.keyword = e.target.value.trim();
        applyFilterAndSort();
      });
    }

    // 2. Chip vùng miền
    regionChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        regionChips.forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
        filterState.region = chip.dataset.region || "all";
        applyFilterAndSort();
      });
    });

    // 3. Sắp xếp
    if (sortSelect) {
      sortSelect.addEventListener("change", (e) => {
        filterState.sortBy = e.target.value;
        applyFilterAndSort();
      });
    }

    // 4. Reset & Retry
    if (btnEmptyResetEl) {
      btnEmptyResetEl.addEventListener("click", () => {
        filterState = { keyword: "", region: "all", sortBy: "default" };
        if (searchInput) searchInput.value = "";
        if (sortSelect) sortSelect.value = "default";
        regionChips.forEach((c) => c.classList.toggle("active", c.dataset.region === "all"));
        applyFilterAndSort();
      });
    }

    if (btnRetryEl) {
      btnRetryEl.addEventListener("click", loadTravelCatalog);
    }

    // 5. Click xem chi tiết card
    if (gridEl) {
      gridEl.addEventListener("click", (e) => {
        const btn = e.target.closest('[data-action="detail"]');
        if (btn) {
          e.preventDefault();
          const id = btn.dataset.id;
          if (id) openDetailModal(id);
        }
      });
    }

    // 6. Đóng modal chi tiết
    if (btnCloseModal) {
      btnCloseModal.addEventListener("click", closeDetailModal);
    }

    if (modalEl) {
      modalEl.addEventListener("click", (e) => {
        if (e.target === modalEl) closeDetailModal();
      });
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modalEl.classList.contains("active")) {
          closeDetailModal();
        }
      });
    }

    // 7. Sidebar mobile
    const sidebarEl = document.querySelector(".dh-sidebar");
    const sidebarToggle = document.querySelector("[data-sidebar-toggle]");
    if (sidebarToggle && sidebarEl) {
      sidebarToggle.addEventListener("click", () => {
        const open = sidebarEl.classList.toggle("is-open");
        sidebarToggle.setAttribute("aria-expanded", String(open));
      });
      document.addEventListener("click", (e) => {
        if (e.target.closest(".dh-sidebar, [data-sidebar-toggle]")) return;
        sidebarEl.classList.remove("is-open");
        sidebarToggle.setAttribute("aria-expanded", "false");
      });
    }
  }

  // ── Khởi tạo ───────────────────────────────────────────────────────────────
  document.addEventListener("DOMContentLoaded", () => {
    initEvents();
    loadTravelCatalog();
  });
})();

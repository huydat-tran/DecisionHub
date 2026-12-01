// =============================================================================
// Trang Khám phá du lịch (Travel Catalog & Quick Filter)
// - Tải danh sách điểm đến du lịch từ API GET /api/v1/travel (fallback /recommend)
// - Lọc nhanh client-side theo từ khóa topbar, vùng miền, sắp xếp và phân trang 6 điểm/trang
// - Xem thông tin chi tiết điểm đến qua Modal #detail_travel
// =============================================================================

(function () {
  "use strict";

  const DEFAULT_IMAGE = "../assets/images/travel/halong.jpg";
  const ITEMS_PER_PAGE = 6;

  // ── DOM Elements ───────────────────────────────────────────────────────────
  const topbarSearchInput = document.getElementById("travel-topbar-search");
  const regionChips = document.querySelectorAll("#chip-catalog-regions .dh-chip");
  const sortSelect = document.getElementById("travel-catalog-sort");
  const countEl = document.getElementById("travel-catalog-count");
  const paginationEl = document.getElementById("travel-pagination");

  const loadingEl = document.getElementById("travel-loading");
  const emptyEl = document.getElementById("travel-empty");
  const errorEl = document.getElementById("travel-error");
  const errorMessageEl = document.getElementById("travel-error-message");
  const btnRetryEl = document.getElementById("btn-travel-retry");
  const btnEmptyResetEl = document.getElementById("btn-travel-empty-reset");

  const gridEl = document.getElementById("travel-catalog-grid");

  // Modal chi tiết
  const modalEl = document.getElementById("detail_travel");
  const modalCardEl = modalEl ? modalEl.querySelector(".travel-detail-modal") : null;
  const detailImgEl = document.getElementById("detailTravelImage");
  const btnCloseModal = document.getElementById("btnCloseTravelDetail");

  // ── State ──────────────────────────────────────────────────────────────────
  let allPlaces = [];
  let filteredPlaces = [];
  let currentPage = 1;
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

  function applyImageFallback(img) {
    if (!(img instanceof HTMLImageElement) || img.dataset.fallbackApplied) return;
    img.dataset.fallbackApplied = "1";
    img.src = DEFAULT_IMAGE;
  }

  function setViewState(mode) {
    if (loadingEl) loadingEl.classList.toggle("d-none", mode !== "loading");
    if (emptyEl) emptyEl.classList.toggle("d-none", mode !== "empty");
    if (errorEl) errorEl.classList.toggle("d-none", mode !== "error");
    if (gridEl) gridEl.classList.toggle("d-none", mode !== "success");
    if (mode !== "success" && paginationEl) {
      paginationEl.innerHTML = "";
      paginationEl.classList.add("d-none");
    }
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
            <img src="${imgSrc}" alt="${name}" class="travel-card-img" loading="lazy">
            <span class="travel-floating-badge">★ ${rating}</span>
            <span class="travel-region-pill">${region}</span>
          </div>

          <div class="travel-card-body">
            <h3 class="travel-card-title">${name}</h3>
            <div class="travel-card-location">
              <span>${province}</span>
            </div>

            <div class="travel-card-specs">
              <div>
                <div class="travel-cost-lbl">Chi phí tham khảo</div>
                <div class="travel-cost-val">${costStr}</div>
              </div>
              <div class="text-end">
                <div class="travel-cost-lbl">Thời lượng</div>
                <div class="travel-duration-val">${duration} giờ</div>
              </div>
            </div>

            ${highlights ? `<div class="travel-tags-wrap">${highlights}</div>` : ""}

            ${desc ? `<p class="travel-card-desc">${desc}</p>` : ""}

            <div class="travel-card-footer">
              <span class="travel-activity-chip">${activity}</span>
              <button
                type="button"
                class="dh-btn dh-btn-sm dh-btn-outline btn-travel-detail"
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

  function renderPagination(totalPages) {
    if (!paginationEl) return;

    if (totalPages <= 1) {
      paginationEl.innerHTML = "";
      paginationEl.classList.add("d-none");
      return;
    }

    const pageButtons = Array.from({ length: totalPages }, (_, index) => {
      const p = index + 1;
      const isActive = p === currentPage;
      return `<button type="button" class="dh-btn dh-btn-sm travel-page-btn ${isActive ? "dh-btn-gradient" : "dh-btn-outline"}" data-page="${p}" ${isActive ? 'aria-current="page"' : ""}>${p}</button>`;
    }).join("");

    paginationEl.innerHTML = `
      <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage - 1}" ${currentPage <= 1 ? "disabled" : ""}>← Trước</button>
      ${pageButtons}
      <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage + 1}" ${currentPage >= totalPages ? "disabled" : ""}>Sau →</button>
    `;
    paginationEl.classList.remove("d-none");
  }

  function renderPage(page) {
    if (!filteredPlaces.length) {
      setViewState("empty");
      if (countEl) countEl.textContent = "Không tìm thấy điểm đến phù hợp";
      return;
    }

    setViewState("success");

    const totalPages = Math.ceil(filteredPlaces.length / ITEMS_PER_PAGE);
    currentPage = Math.min(Math.max(1, page), totalPages);
    const startIndex = (currentPage - 1) * ITEMS_PER_PAGE;
    const endIndex = Math.min(startIndex + ITEMS_PER_PAGE, filteredPlaces.length);

    if (gridEl) {
      gridEl.innerHTML = filteredPlaces
        .slice(startIndex, endIndex)
        .map(renderCard)
        .join("");
    }
    if (countEl) {
      const suffix =
        filteredPlaces.length !== allPlaces.length
          ? ` (lọc từ ${allPlaces.length})`
          : "";
      countEl.textContent =
        totalPages > 1
          ? `Hiển thị ${startIndex + 1}–${endIndex} / ${filteredPlaces.length} điểm đến${suffix} (Trang ${currentPage}/${totalPages})`
          : `Hiển thị ${filteredPlaces.length} điểm đến du lịch${suffix}`;
    }

    renderPagination(totalPages);
  }

  // ── Lọc và Sắp xếp danh sách ──────────────────────────────────────────────
  function applyFilterAndSort(page = 1) {
    let list = [...allPlaces];

    if (filterState.region && filterState.region !== "all") {
      const regLower = filterState.region.toLowerCase();
      list = list.filter((p) =>
        String(p.region || "").toLowerCase().includes(regLower),
      );
    }

    if (filterState.keyword) {
      const kw = filterState.keyword.toLowerCase();
      list = list.filter((p) => {
        const hl = Array.isArray(p.highlights)
          ? p.highlights.join(" ")
          : String(p.highlights || "");
        const haystack = [
          p.name,
          p.province_city,
          p.region,
          p.activity_type,
          p.description,
          hl,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return haystack.includes(kw);
      });
    }

    if (filterState.sortBy === "cost-asc") {
      list.sort((a, b) => (a.estimated_cost ?? 0) - (b.estimated_cost ?? 0));
    } else if (filterState.sortBy === "cost-desc") {
      list.sort((a, b) => (b.estimated_cost ?? 0) - (a.estimated_cost ?? 0));
    } else if (filterState.sortBy === "rating-desc") {
      list.sort((a, b) => (b.rating ?? 0) - (a.rating ?? 0));
    } else if (filterState.sortBy === "duration-asc") {
      list.sort((a, b) => (a.estimated_duration ?? 0) - (b.estimated_duration ?? 0));
    }

    filteredPlaces = list;
    renderPage(page);
  }

  // ── Xem chi tiết Modal ─────────────────────────────────────────────────────
  function openDetailModal(id) {
    if (!modalEl) return;
    const item = allPlaces.find(
      (p) => String(p.id) === String(id) || String(p.destination_id) === String(id),
    );
    if (!item) return;

    const regEl = document.getElementById("detailTravelRegion");
    const priceEl = document.getElementById("detailTravelPrice");
    const durEl = document.getElementById("detailTravelDuration");
    const titleEl = document.getElementById("detailTravelTitle");
    const locEl = document.getElementById("detailTravelLocation");
    const actEl = document.getElementById("detailTravelActivity");
    const descEl = document.getElementById("detailTravelDesc");
    const hlListEl = document.getElementById("detailHighlightsList");
    const ratingEl = document.getElementById("detailTravelRating");

    if (detailImgEl) {
      delete detailImgEl.dataset.fallbackApplied;
      detailImgEl.src = DEFAULT_IMAGE;
      detailImgEl.alt = item.name || "Chi tiết điểm đến";
      if (item.image_url) detailImgEl.src = item.image_url;
    }
    if (regEl) regEl.textContent = item.region || "Điểm đến";
    if (priceEl) priceEl.textContent = fmtVnd(item.estimated_cost);
    if (durEl) durEl.textContent = `Thời lượng: ${item.estimated_duration ?? 0} giờ`;
    if (titleEl) titleEl.textContent = item.name || "";
    if (locEl) locEl.textContent = item.province_city || "";
    if (actEl) actEl.textContent = item.activity_type || "Trải nghiệm";
    if (descEl) {
      descEl.textContent =
        item.description || "Chưa có mô tả chi tiết cho điểm đến này.";
    }
    if (ratingEl) {
      ratingEl.textContent =
        item.rating != null ? Number(item.rating).toFixed(1) : "4.5";
    }

    const rawHl = Array.isArray(item.highlights)
      ? item.highlights
      : typeof item.highlights === "string"
        ? item.highlights.split(",")
        : [];
    if (hlListEl) {
      hlListEl.innerHTML = rawHl.length
        ? rawHl
            .map((h) => `<span class="travel-tag-pill">${esc(String(h).trim())}</span>`)
            .join("")
        : `<span class="dh-muted dh-small">Đang cập nhật hoạt động nổi bật</span>`;
    }

    if (modalCardEl) modalCardEl.scrollTop = 0;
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
      try {
        const res = await api.get("/api/v1/travel");
        data = res && res.data ? res.data : res;
      } catch (err) {
        const resRec = await api.post("/api/v1/travel/recommend", { limit: 50 });
        const d = resRec && resRec.data ? resRec.data : resRec;
        data = d && Array.isArray(d.items) ? d.items : [];
      }

      allPlaces = Array.isArray(data) ? data : [];
      applyFilterAndSort(1);
    } catch (err) {
      setViewState("error");
      if (errorMessageEl) {
        errorMessageEl.textContent =
          err.message || "Không thể kết nối máy chủ. Vui lòng thử lại.";
      }
      if (countEl) countEl.textContent = "Lỗi tải dữ liệu";
    }
  }

  // ── Đăng ký sự kiện ────────────────────────────────────────────────────────
  function initEvents() {
    if (topbarSearchInput) {
      topbarSearchInput.addEventListener("input", (e) => {
        filterState.keyword = e.target.value.trim();
        applyFilterAndSort(1);
      });
    }

    regionChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        regionChips.forEach((c) => {
          const active = c === chip;
          c.classList.toggle("active", active);
          c.setAttribute("aria-pressed", String(active));
        });
        filterState.region = chip.dataset.region || "all";
        applyFilterAndSort(1);
      });
    });

    if (sortSelect) {
      sortSelect.addEventListener("change", (e) => {
        filterState.sortBy = e.target.value;
        applyFilterAndSort(1);
      });
    }

    if (paginationEl) {
      paginationEl.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-page]");
        if (!btn || btn.disabled) return;
        const targetPage = Number(btn.dataset.page);
        if (Number.isInteger(targetPage) && targetPage !== currentPage) {
          renderPage(targetPage);
          (gridEl.closest(".travel-results-section") || gridEl).scrollIntoView({
            behavior: "smooth",
            block: "start",
          });
        }
      });
    }

    if (btnEmptyResetEl) {
      btnEmptyResetEl.addEventListener("click", () => {
        filterState = { keyword: "", region: "all", sortBy: "default" };
        if (topbarSearchInput) topbarSearchInput.value = "";
        if (sortSelect) sortSelect.value = "default";
        regionChips.forEach((c) => {
          const active = c.dataset.region === "all";
          c.classList.toggle("active", active);
          c.setAttribute("aria-pressed", String(active));
        });
        applyFilterAndSort(1);
      });
    }

    if (btnRetryEl) {
      btnRetryEl.addEventListener("click", loadTravelCatalog);
    }

    if (detailImgEl) {
      detailImgEl.addEventListener("error", () => applyImageFallback(detailImgEl));
    }

    if (gridEl) {
      gridEl.addEventListener("click", (e) => {
        const btn = e.target.closest('[data-action="detail"]');
        if (btn) {
          e.preventDefault();
          const id = btn.dataset.id;
          if (id) openDetailModal(id);
        }
      });
      gridEl.addEventListener("error", (e) => applyImageFallback(e.target), true);
    }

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

    // Sidebar mobile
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

  document.addEventListener("DOMContentLoaded", () => {
    initEvents();
    loadTravelCatalog();
  });
})();

// Trang Khám phá món ăn (Food)
// - Lấy danh sách món ăn từ GET /api/v1/food (đầy đủ trạng thái Loading, Empty, Error + Retry)
// - Hỗ trợ tìm kiếm nhanh, lọc loại bữa ăn và sắp xếp trên danh sách đã tải
// - Khi bấm nút "Xem chi tiết", gọi GET /api/v1/food/{id} và hiển thị modal chi tiết món ăn (#detall_food).

const DEFAULT_FOOD_IMAGE = "../assets/images/foods/hihi.png";
const FOODS_PER_PAGE = 8;

const MEAL_LABELS = {
  breakfast: "Bữa sáng",
  lunch: "Bữa trưa",
  dinner: "Bữa tối",
  snack: "Bữa nhẹ",
};

const gridEl = document.getElementById("food-results-grid");
const loadingEl = document.getElementById("food-loading");
const emptyEl = document.getElementById("food-empty");
const emptyTitleEl = document.getElementById("food-empty-title");
const emptyDescEl = document.getElementById("food-empty-desc");
const errorEl = document.getElementById("food-error");
const errorMessageEl = document.getElementById("food-error-message");
const btnRetryEl = document.getElementById("btn-food-retry");
const btnEmptyResetEl = document.getElementById("btn-food-empty-reset");
const countEl = document.getElementById("food-results-count");
const paginationEl = document.getElementById("food-pagination");
const detailOverlayEl = document.getElementById("detall_food");
const btnCloseDetailEl = document.getElementById("btnCloseDetail");

const searchInputEl = document.getElementById("food-search-input");
const topbarSearchEl = document.getElementById("food-topbar-search");
const mealFiltersEl = document.getElementById("food-meal-filters");
const sortSelectEl = document.getElementById("food-sort-select");
const clearFiltersBtnEl = document.getElementById("btn-food-clear-filters");

let allFoods = [];
let filteredFoods = [];
let currentPage = 1;
let isLoadingFoods = false;
let isLoadingDetail = false;

const filterState = {
  keyword: "",
  meal: "all",
  sort: "default",
};

function formatPriceText(price) {
  if (typeof formatMoney === "function") return formatMoney(price);
  return `${Number(price || 0).toLocaleString("vi-VN")} ₫`;
}

function hasActiveFilters() {
  return (
    Boolean(filterState.keyword.trim()) ||
    filterState.meal !== "all" ||
    filterState.sort !== "default"
  );
}

function setCatalogState(mode) {
  if (loadingEl) loadingEl.classList.toggle("d-none", mode !== "loading");
  if (emptyEl) emptyEl.classList.toggle("d-none", mode !== "empty");
  if (errorEl) errorEl.classList.toggle("d-none", mode !== "error");
  if (gridEl) gridEl.classList.toggle("d-none", mode !== "success");
  if (mode !== "success" && paginationEl) {
    paginationEl.innerHTML = "";
    paginationEl.classList.add("d-none");
  }
}

function getFilteredFoods() {
  const kw = filterState.keyword.trim().toLowerCase();
  const list = allFoods.filter((item) => {
    if (filterState.meal !== "all" && item.meal_type !== filterState.meal) {
      return false;
    }
    if (!kw) return true;
    const name = String(item.name || "").toLowerCase();
    const desc = String(item.description || "").toLowerCase();
    const tags = Array.isArray(item.tags)
      ? item.tags.join(" ").toLowerCase()
      : "";
    return name.includes(kw) || desc.includes(kw) || tags.includes(kw);
  });

  if (filterState.sort === "price-asc") {
    return list.slice().sort((a, b) => Number(a.price || 0) - Number(b.price || 0));
  }
  if (filterState.sort === "price-desc") {
    return list.slice().sort((a, b) => Number(b.price || 0) - Number(a.price || 0));
  }
  if (filterState.sort === "prep-asc") {
    return list.slice().sort((a, b) => {
      const pa = a.prep_time == null ? Number.MAX_SAFE_INTEGER : Number(a.prep_time);
      const pb = b.prep_time == null ? Number.MAX_SAFE_INTEGER : Number(b.prep_time);
      return pa - pb;
    });
  }
  return list;
}

function renderFoodCards(foods) {
  if (!gridEl) return;

  gridEl.innerHTML = foods
    .map((item) => {
      const name = escapeHtml(item.name);
      const description = escapeHtml(
        item.description || "Món ăn thơm ngon, dễ lựa chọn cho bữa ăn hôm nay.",
      );
      const imageSrc = escapeHtml(item.image_url || DEFAULT_FOOD_IMAGE);
      const idVal = escapeHtml(item.id);
      const mealLabel = escapeHtml(
        MEAL_LABELS[item.meal_type] || item.meal_type || "Món ăn",
      );
      const priceText = escapeHtml(formatPriceText(item.price));
      const prepHtml =
        item.prep_time != null
          ? `<span class="food-card-prep-pill">${escapeHtml(item.prep_time)} phút</span>`
          : "";
      const tags = Array.isArray(item.tags) ? item.tags.slice(0, 3) : [];
      const tagsHtml = tags.length
        ? `<ul class="list-unstyled card-tags-list">${tags
            .map((tag) => `<li class="card-tag-item">#${escapeHtml(tag)}</li>`)
            .join("")}</ul>`
        : "";

      return `
        <article class="card" data-food-id="${idVal}">
          <div class="food-card-media">
            <img
              src="${imageSrc}"
              class="card-img-top"
              alt="${name}"
              loading="lazy"
            />
            <span class="food-card-meal-pill">${mealLabel}</span>
            ${prepHtml}
          </div>
          <div class="card-body">
            <div class="food-card-head">
              <h5 class="card-title" title="${name}">${name}</h5>
              <span class="food-card-price">${priceText}</span>
            </div>
            <p class="card-text">${description}</p>
            ${tagsHtml}
            <div class="card-detail-book">
              <a
                href="#"
                class="btn-food-detail"
                data-food-id="${idVal}"
                data-action="detail"
              >Xem chi tiết</a>
            </div>
          </div>
        </article>`;
    })
    .join("");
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
    return `<button type="button" class="dh-btn dh-btn-sm food-page-btn ${isActive ? "dh-btn-gradient" : "dh-btn-outline"}" data-page="${p}" ${isActive ? 'aria-current="page"' : ""}>${p}</button>`;
  }).join("");

  paginationEl.innerHTML = `
    <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage - 1}" ${currentPage <= 1 ? "disabled" : ""}>← Trước</button>
    ${pageButtons}
    <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage + 1}" ${currentPage >= totalPages ? "disabled" : ""}>Sau →</button>
  `;
  paginationEl.classList.remove("d-none");
}

function renderPage(page) {
  if (!gridEl) return;

  filteredFoods = getFilteredFoods();
  if (clearFiltersBtnEl) {
    clearFiltersBtnEl.classList.toggle("d-none", !hasActiveFilters());
  }

  if (!filteredFoods.length) {
    gridEl.innerHTML = "";
    setCatalogState("empty");
    const isFilteredEmpty = allFoods.length > 0 && hasActiveFilters();
    if (emptyTitleEl) {
      emptyTitleEl.textContent = isFilteredEmpty
        ? "Không tìm thấy món ăn phù hợp"
        : "Chưa có món ăn nào trong danh mục";
    }
    if (emptyDescEl) {
      emptyDescEl.textContent = isFilteredEmpty
        ? "Thử đổi từ khóa tìm kiếm hoặc chọn lại loại bữa ăn để xem thêm lựa chọn."
        : "Hiện chưa có dữ liệu món ăn khả dụng. Bạn có thể tải lại danh sách hoặc chuyển sang trang gợi ý theo tiêu chí.";
    }
    if (btnEmptyResetEl) {
      btnEmptyResetEl.textContent = isFilteredEmpty
        ? "Xoá bộ lọc"
        : "Tải lại danh sách";
    }
    if (countEl) {
      countEl.textContent = isFilteredEmpty
        ? `0 / ${allFoods.length} món ăn phù hợp`
        : "Hiển thị 0 món ăn";
    }
    return;
  }

  setCatalogState("success");

  const totalPages = Math.ceil(filteredFoods.length / FOODS_PER_PAGE);
  currentPage = Math.min(Math.max(1, page), totalPages);
  const startIndex = (currentPage - 1) * FOODS_PER_PAGE;
  const endIndex = Math.min(startIndex + FOODS_PER_PAGE, filteredFoods.length);

  renderFoodCards(filteredFoods.slice(startIndex, endIndex));

  if (countEl) {
    const suffix =
      filteredFoods.length !== allFoods.length
        ? ` (lọc từ ${allFoods.length})`
        : "";
    countEl.textContent = `Hiển thị ${startIndex + 1}–${endIndex} / ${filteredFoods.length} món ăn${suffix}`;
  }

  renderPagination(totalPages);
}

function resetFilters() {
  filterState.keyword = "";
  filterState.meal = "all";
  filterState.sort = "default";
  if (searchInputEl) searchInputEl.value = "";
  if (topbarSearchEl) topbarSearchEl.value = "";
  if (sortSelectEl) sortSelectEl.value = "default";
  if (mealFiltersEl) {
    mealFiltersEl.querySelectorAll("[data-meal]").forEach((chip) => {
      const active = chip.dataset.meal === "all";
      chip.classList.toggle("active", active);
      chip.setAttribute("aria-pressed", String(active));
    });
  }
  renderPage(1);
}

function renderFoodDetail(food) {
  if (!detailOverlayEl) return;

  const imgEl = document.getElementById("mainFoodImage");
  const mealBadgeEl = document.getElementById("detailMealBadge");
  const priceEl = document.getElementById("detailFoodPrice");
  const prepTimeEl = document.getElementById("detailFoodPrepTime");
  const titleEl = document.getElementById("detailFoodTitle");
  const descEl = document.getElementById("detailFoodDesc");
  const ingTitleEl = document.getElementById("detailIngredientTitle");
  const ingListEl = document.getElementById("ingredientList");
  const tagTitleEl = document.getElementById("detailTagTitle");
  const tagListEl = document.getElementById("detailTagList");

  if (imgEl) {
    imgEl.src = food.image_url || DEFAULT_FOOD_IMAGE;
    imgEl.alt = food.name || "Chi tiết món ăn";
  }
  if (mealBadgeEl) {
    mealBadgeEl.textContent =
      MEAL_LABELS[food.meal_type] || food.meal_type || "Món ăn";
  }
  if (priceEl) {
    priceEl.textContent = formatPriceText(food.price);
  }
  if (prepTimeEl) {
    prepTimeEl.textContent =
      food.prep_time != null ? `Chuẩn bị: ${food.prep_time} phút` : "";
  }
  if (titleEl) {
    titleEl.textContent = food.name || "";
  }
  if (descEl) {
    descEl.textContent = food.description || "Chưa có mô tả cho món ăn này.";
  }

  const ingredients = Array.isArray(food.ingredients) ? food.ingredients : [];
  if (ingTitleEl) {
    ingTitleEl.textContent = `Nguyên liệu chính (${ingredients.length})`;
  }
  if (ingListEl) {
    ingListEl.innerHTML = ingredients.length
      ? ingredients
          .map(
            (ing) => `
              <li class="ingredient-item d-flex align-items-center">
                <span class="ingredient-name">${escapeHtml(ing.name)}</span>
              </li>`,
          )
          .join("")
      : `<li class="ingredient-item"><span class="ingredient-name">Chưa có thông tin nguyên liệu</span></li>`;
  }

  const tags = Array.isArray(food.tags) ? food.tags : [];
  if (tagTitleEl) {
    tagTitleEl.textContent = `Nhãn món ăn (${tags.length})`;
  }
  if (tagListEl) {
    tagListEl.innerHTML = tags.length
      ? tags
          .map((tag) => `<li class="detail-tag-item">#${escapeHtml(tag)}</li>`)
          .join("")
      : `<li class="detail-tag-item">Chưa có nhãn</li>`;
  }

  detailOverlayEl.classList.add("active");
}

async function showFoodDetail(foodId) {
  if (!foodId || isLoadingDetail) return;
  isLoadingDetail = true;

  try {
    const response = await api.get(`/api/v1/food/${encodeURIComponent(foodId)}`);
    if (response && response.data) {
      renderFoodDetail(response.data);
    }
  } catch (error) {
    if (typeof showToast === "function") {
      showToast(
        (error && error.message) || "Không thể tải chi tiết món ăn. Vui lòng thử lại.",
        "error",
      );
    }
  } finally {
    isLoadingDetail = false;
  }
}

function handleDetailClick(event, foodId) {
  if (event) event.preventDefault();
  showFoodDetail(foodId);
}

function closeFoodDetail() {
  if (detailOverlayEl) {
    detailOverlayEl.classList.remove("active");
  }
}

window.handleDetailClick = handleDetailClick;
window.showFoodDetail = showFoodDetail;

if (gridEl) {
  gridEl.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-action='detail']");
    if (!btn) return;
    event.preventDefault();
    showFoodDetail(btn.dataset.foodId);
  });
}

if (btnCloseDetailEl) {
  btnCloseDetailEl.addEventListener("click", closeFoodDetail);
}

if (detailOverlayEl) {
  detailOverlayEl.addEventListener("click", (event) => {
    if (event.target === detailOverlayEl) {
      closeFoodDetail();
    }
  });
}

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeFoodDetail();
  }
});

if (paginationEl) {
  paginationEl.addEventListener("click", (event) => {
    const btn = event.target.closest("button[data-page]");
    if (!btn || btn.disabled) return;
    const targetPage = Number(btn.dataset.page);
    if (Number.isInteger(targetPage) && targetPage !== currentPage) {
      renderPage(targetPage);
      (gridEl.closest(".food-catalog-section") || gridEl).scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    }
  });
}

function syncKeyword(value, source) {
  filterState.keyword = value;
  if (searchInputEl && source !== searchInputEl) searchInputEl.value = value;
  if (topbarSearchEl && source !== topbarSearchEl) topbarSearchEl.value = value;
  if (!isLoadingFoods && allFoods.length) renderPage(1);
}

if (searchInputEl) {
  searchInputEl.addEventListener("input", (event) => {
    syncKeyword(event.target.value, searchInputEl);
  });
}

if (topbarSearchEl) {
  topbarSearchEl.addEventListener("input", (event) => {
    syncKeyword(event.target.value, topbarSearchEl);
  });
}

if (mealFiltersEl) {
  mealFiltersEl.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-meal]");
    if (!chip) return;
    filterState.meal = chip.dataset.meal || "all";
    mealFiltersEl.querySelectorAll("[data-meal]").forEach((el) => {
      const active = el === chip;
      el.classList.toggle("active", active);
      el.setAttribute("aria-pressed", String(active));
    });
    if (!isLoadingFoods && allFoods.length) renderPage(1);
  });
}

if (sortSelectEl) {
  sortSelectEl.addEventListener("change", (event) => {
    filterState.sort = event.target.value || "default";
    if (!isLoadingFoods && allFoods.length) renderPage(1);
  });
}

if (clearFiltersBtnEl) {
  clearFiltersBtnEl.addEventListener("click", resetFilters);
}

async function loadAllFoods() {
  if (!gridEl || isLoadingFoods) return;

  isLoadingFoods = true;
  if (btnRetryEl) btnRetryEl.disabled = true;
  if (btnEmptyResetEl) btnEmptyResetEl.disabled = true;
  if (countEl) countEl.textContent = "Đang tải danh sách món ăn...";
  setCatalogState("loading");

  try {
    const response = await api.get("/api/v1/food");
    allFoods = response && Array.isArray(response.data) ? response.data : [];
    renderPage(1);
  } catch (error) {
    const friendlyMessage =
      (error && error.message) ||
      "Không thể tải danh sách món ăn từ máy chủ. Vui lòng kiểm tra kết nối và thử lại.";
    if (errorMessageEl) errorMessageEl.textContent = friendlyMessage;
    if (countEl) countEl.textContent = "Tải danh sách món ăn không thành công";
    setCatalogState("error");
    if (typeof showToast === "function") {
      showToast(friendlyMessage, "error");
    }
  } finally {
    isLoadingFoods = false;
    if (btnRetryEl) btnRetryEl.disabled = false;
    if (btnEmptyResetEl) btnEmptyResetEl.disabled = false;
  }
}

if (btnRetryEl) {
  btnRetryEl.addEventListener("click", loadAllFoods);
}
if (btnEmptyResetEl) {
  btnEmptyResetEl.addEventListener("click", () => {
    if (allFoods.length > 0 && hasActiveFilters()) {
      resetFilters();
    } else {
      loadAllFoods();
    }
  });
}

// ---------- Menu mobile ----------
const sidebarEl = document.querySelector(".dh-sidebar");
const sidebarToggleEl = document.querySelector("[data-sidebar-toggle]");

if (sidebarToggleEl && sidebarEl) {
  sidebarToggleEl.addEventListener("click", () => {
    const isOpen = sidebarEl.classList.toggle("is-open");
    sidebarToggleEl.setAttribute("aria-expanded", String(isOpen));
  });

  document.addEventListener("click", (event) => {
    if (event.target.closest(".dh-sidebar, [data-sidebar-toggle]")) return;
    sidebarEl.classList.remove("is-open");
    sidebarToggleEl.setAttribute("aria-expanded", "false");
  });
}

loadAllFoods();

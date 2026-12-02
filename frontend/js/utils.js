// Các hàm tiện ích dùng chung cho nhiều trang.

// Chống XSS: luôn dùng hàm này khi chèn dữ liệu người dùng nhập vào innerHTML
function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = value ?? "";
  return div.innerHTML;
}

// 45000 -> "45.000 ₫"
function formatMoney(value) {
  return Number(value).toLocaleString("vi-VN") + " ₫";
}

// "2026-11-04T09:30:00" -> "09:30 4/11/2026"
function formatDateTime(value) {
  const d = new Date(value);
  return d.toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }) + " " +
    d.toLocaleDateString("vi-VN");
}

// Hiện thông báo nhỏ ở góc màn hình. type: "success" | "error"
function showToast(message, type = "success") {
  let container = document.querySelector(".dh-toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "dh-toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = `dh-toast dh-toast-${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transition = "opacity 0.3s ease";
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Tạo HTML phân trang: giữ nút Trước/Sau và luôn hiển thị 4 ô số trang ở hai đầu,
// tự động trượt (ẩn trang cũ, hiện trang kế tiếp) khi bấm vào trang trong dải và rút gọn phần giữa bằng "..."
function buildPaginationHtml(currentPage, totalPages, pageBtnClass) {
  const pages = new Set();
  if (totalPages <= 4) {
    for (let i = 1; i <= totalPages; i += 1) pages.add(i);
  } else if (currentPage <= Math.ceil(totalPages / 2)) {
    const start = Math.min(currentPage, totalPages - 3);
    pages.add(start);
    pages.add(start + 1);
    pages.add(totalPages - 1);
    pages.add(totalPages);
  } else {
    const end = Math.max(currentPage, 4);
    pages.add(1);
    pages.add(2);
    pages.add(end - 1);
    pages.add(end);
  }

  const sorted = Array.from(pages).sort((a, b) => a - b);
  const itemsHtml = [];
  for (let i = 0; i < sorted.length; i += 1) {
    const p = sorted[i];
    if (i > 0 && p - sorted[i - 1] > 1) {
      itemsHtml.push('<span class="dh-page-ellipsis" aria-hidden="true">...</span>');
    }
    const isActive = p === currentPage;
    itemsHtml.push(
      `<button type="button" class="dh-btn dh-btn-sm ${pageBtnClass} ${isActive ? "dh-btn-gradient" : "dh-btn-outline"}" data-page="${p}" ${isActive ? 'aria-current="page"' : ""}>${p}</button>`,
    );
  }

  return `
    <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage - 1}" ${currentPage <= 1 ? "disabled" : ""}>← Trước</button>
    ${itemsHtml.join("")}
    <button type="button" class="dh-btn dh-btn-sm dh-btn-outline" data-page="${currentPage + 1}" ${currentPage >= totalPages ? "disabled" : ""}>Sau →</button>
  `;
}

// Kiểm thử điều hướng sau đăng nhập theo vai trò (ADMIN -> Admin Dashboard,
// USER -> User Homepage) trong frontend/js/pages/signup.js.
//
// Chạy: node frontend/tests/login-redirect.test.js

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const signupSource = fs.readFileSync(
  path.join(__dirname, "..", "js", "pages", "signup.js"),
  "utf8",
);

const results = [];
function check(name, actual, expected) {
  const ok = actual === expected;
  results.push({ ok, name, actual, expected });
}

// Chỉ chạy phần định hướng: cắt file tại điểm bắt đầu handler submit login
// để không cần DOM đầy đủ (form, Swal, ...).
const redirectStart = signupSource.indexOf("// Quy ước lưu token");
const redirectEnd = signupSource.indexOf("// Quy tắc validate");
const redirectSection = signupSource.slice(redirectStart, redirectEnd);

// appUrl giống hệt js/api.js: tính đường dẫn tương đối từ thư mục gốc frontend.
function makeAppUrl(currentPathname) {
  const frontendRootDir = () => {
    const idx = currentPathname.indexOf("/pages/");
    if (idx !== -1) return currentPathname.slice(0, idx + 1);
    return currentPathname.slice(0, currentPathname.lastIndexOf("/") + 1);
  };
  const pathFromFrontendRoot = () =>
    currentPathname.slice(frontendRootDir().length);
  const currentDirFromRoot = () => {
    const rel = pathFromFrontendRoot();
    const idx = rel.lastIndexOf("/");
    return idx === -1 ? "" : rel.slice(0, idx + 1);
  };
  return (targetFromRoot) => {
    const dir = currentDirFromRoot();
    if (targetFromRoot.indexOf(dir) === 0) {
      return targetFromRoot.slice(dir.length);
    }
    const levels = dir.split("/").filter(Boolean).length;
    return "../".repeat(levels) + targetFromRoot;
  };
}

// Chạy signup.js với URLSearchParams rỗng -> không có ?redirect=
function loadSignup(currentPathname = "/frontend/pages/signup.html", search = "") {
  const context = vm.createContext({
    console,
    URLSearchParams,
    window: { location: { pathname: currentPathname, search } },
    document: { getElementById: () => null, querySelectorAll: () => [] },
    api: { appUrl: makeAppUrl(currentPathname) },
  });
  vm.runInContext(redirectSection + "\nglobalThis.__redirect = getRedirectUrl;", context);
  return context;
}

// Case 1: ADMIN đăng nhập thành công -> Admin Dashboard
let ctx = loadSignup();
check(
  "ADMIN -> Admin Dashboard (admin/pages/dashboard.html)",
  ctx.__redirect("ADMIN"),
  "../admin/pages/dashboard.html",
);

// Case 2: USER đăng nhập thành công -> User Homepage
ctx = loadSignup();
check(
  "USER -> User Homepage (dashboard.html)",
  ctx.__redirect("USER"),
  "../dashboard.html",
);

// Role không xác định -> về User Homepage (an toàn, không vào khu vực quản trị)
ctx = loadSignup();
check(
  "Role lạ -> User Homepage",
  ctx.__redirect("UNKNOWN"),
  "../dashboard.html",
);
ctx = loadSignup();
check(
  "Không có role -> User Homepage",
  ctx.__redirect(undefined),
  "../dashboard.html",
);

// ADMIN luôn về Admin Dashboard, kể cả khi có ?redirect= trỏ về trang người dùng
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=pages/food.html");
check(
  "ADMIN có ?redirect= -> vẫn về Admin Dashboard",
  ctx.__redirect("ADMIN"),
  "../admin/pages/dashboard.html",
);

// USER có ?redirect= hợp lệ -> quay lại trang đang xem (giữ hành vi cũ)
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=pages/food.html");
check(
  "USER có ?redirect= hợp lệ -> quay lại trang đang xem",
  ctx.__redirect("USER"),
  "food.html",
);

// USER có ?redirect= không hợp lệ (ngoài frontend) -> về User Homepage
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=https://evil.example.com");
check(
  "USER có ?redirect= ngoài nội bộ -> User Homepage",
  ctx.__redirect("USER"),
  "../dashboard.html",
);

// USER có ?redirect= tới trang ở thư mục gốc frontend -> quay lại trang đó
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=index.html");
check(
  "USER có ?redirect= tới trang gốc -> quay lại trang đó",
  ctx.__redirect("USER"),
  "../index.html",
);

// USER có ?redirect= kèm query string -> giữ nguyên query string
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=pages%2Ffood.html%3Fq%3Dpho");
check(
  "USER có ?redirect= kèm query string -> giữ query string",
  ctx.__redirect("USER"),
  "food.html?q=pho",
);

// ?redirect= dạng javascript: -> chặn, về User Homepage
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=javascript:alert(1)");
check(
  "USER có ?redirect= javascript: -> User Homepage",
  ctx.__redirect("USER"),
  "../dashboard.html",
);

// ?redirect= dạng đường dẫn leo thư mục -> chặn, về User Homepage
ctx = loadSignup("/frontend/pages/signup.html", "?redirect=../../etc/passwd");
check(
  "USER có ?redirect= leo thư mục -> User Homepage",
  ctx.__redirect("USER"),
  "../dashboard.html",
);

// Trang ở thư mục gốc frontend -> đường dẫn không có tiền tố ".."
ctx = loadSignup("/frontend/dashboard.html");
check(
  "ADMIN từ trang thư mục gốc -> admin/pages/dashboard.html",
  ctx.__redirect("ADMIN"),
  "admin/pages/dashboard.html",
);

const failed = results.filter((r) => !r.ok);
results.forEach((r) => {
  console.log(
    (r.ok ? "PASS" : "FAIL") +
      " - " +
      r.name +
      (r.ok ? "" : ` (expected: ${r.expected}, actual: ${r.actual})`),
  );
});
process.exit(failed.length ? 1 : 0);

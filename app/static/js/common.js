const TOKEN_KEY = "fupanben_token";
const USER_KEY = "fupanben_user";

function getToken() {
  return localStorage.getItem(TOKEN_KEY) || "";
}

function setAuth(token, username) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, username);
}

function clearAuth() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

function isLoggedIn() {
  return !!getToken();
}

async function api(path, options) {
  options = options || {};
  const headers = { "Content-Type": "application/json" };
  if (options.headers) Object.assign(headers, options.headers);
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;
  let resp;
  try {
    resp = await fetch("/api" + path, { ...options, headers });
  } catch (e) {
    throw new Error("网络异常，请检查网络后重试");
  }
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    if (resp.status === 401) {
      clearAuth();
      location.href = "/login";
    }
    let detail = data.detail;
    if (Array.isArray(detail)) {
      detail = detail.map((d) => (d.loc ? d.loc[d.loc.length - 1] + ": " : "") + (d.msg || "")).join("；");
    }
    throw new Error(detail || "请求失败(" + resp.status + ")");
  }
  return data;
}

function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );
}

function toast(msg, ok) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.className = "toast show " + (ok === false ? "err" : "ok");
  clearTimeout(el._t);
  el._t = setTimeout(() => (el.className = "toast"), 2500);
}

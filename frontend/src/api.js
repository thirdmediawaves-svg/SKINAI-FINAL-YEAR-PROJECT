// Small wrapper around fetch: adds the JWT token and turns API errors into readable messages.
const TOKEN_KEY = "skincare_token";
const USER_KEY = "skincare_user";

export const session = {
  get token() { return localStorage.getItem(TOKEN_KEY); },
  get user() { try { return JSON.parse(localStorage.getItem(USER_KEY)); } catch { return null; } },
  save(token, user) { localStorage.setItem(TOKEN_KEY, token); localStorage.setItem(USER_KEY, JSON.stringify(user)); },
  clear() { localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(USER_KEY); },
};

function readableError(detail, status) {
  if (Array.isArray(detail)) {               // FastAPI validation errors (422)
    return detail.map((d) => (d.msg || "").replace(/^Value error, /, "")).join(" ");
  }
  return detail || `Request failed (${status})`;
}

export async function api(path, { method = "GET", body, form } = {}) {
  const headers = {};
  if (session.token) headers.Authorization = `Bearer ${session.token}`;
  let payload;
  if (form) payload = form;                                   // multipart (photo upload)
  else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

  const res = await fetch(path, { method, headers, body: payload });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && session.token) {                  // expired / deactivated -> back to login
    session.clear();
    window.dispatchEvent(new Event("session-expired"));
  }
  if (!res.ok) throw new Error(readableError(data.detail, res.status));
  return data;
}

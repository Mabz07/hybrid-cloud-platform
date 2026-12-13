const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((e) => e.msg).join("; ")
      : data.detail || `Request failed (${res.status})`;
    throw new Error(detail);
  }
  return data;
}

export const api = {
  getHealth: () => request("/api/health"),
  getConfig: () => request("/api/config"),
  getTargets: () => request("/api/targets"),
  listDeployments: () => request("/api/deployments"),
  getDeployment: (id) => request(`/api/deployments/${id}`),
  createDeployment: (payload) =>
    request("/api/deployments", { method: "POST", body: JSON.stringify(payload) }),
  triggerDeployment: (id) =>
    request(`/api/deployments/${id}/trigger`, { method: "POST" }),
  listRules: () => request("/api/security/rules"),
  createRule: (payload) =>
    request("/api/security/rules", { method: "POST", body: JSON.stringify(payload) }),
  updateRule: (id, payload) =>
    request(`/api/security/rules/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteRule: (id) =>
    request(`/api/security/rules/${id}`, { method: "DELETE" }),
  applyRule: (id) =>
    request(`/api/security/rules/${id}/apply`, { method: "POST" }),
};
const BASE = "/api";

async function request(path, { method = "GET", body } = {}) {
  const response = await fetch(BASE + path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const data = await response.json();
      if (data && data.detail) {
        detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      }
    } catch (_) {
      /* JSON でないエラーはそのまま */
    }
    throw new Error(detail);
  }
  if (response.status === 204) return null;
  return response.json();
}

const qs = (params) => {
  const search = new URLSearchParams();
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "" && value !== "all") {
      search.append(key, value);
    }
  });
  const text = search.toString();
  return text ? `?${text}` : "";
};

export const api = {
  health: () => request("/health"),
  months: () => request("/master/months"),
  customers: () => request("/master/customers"),
  suppliers: () => request("/master/suppliers"),
  products: () => request("/master/products"),

  dashboard: (month) => request(`/dashboard/summary${qs({ month })}`),
  plans: (params) => request(`/sales-plans${qs(params)}`),
  updatePlan: (id, body) => request(`/sales-plans/${id}`, { method: "PATCH", body }),
  planForecasts: (id) => request(`/sales-plans/${id}/forecasts`),
  changePlanForecast: (id, body) => request(`/sales-plans/${id}/forecast`, { method: "POST", body }),
  forecastIncreases: (month) => request(`/forecast-increases${qs({ month })}`),
  shortages: (month) => request(`/shortages${qs({ month })}`),

  orders: (params) => request(`/sales-orders${qs(params)}`),
  createOrder: (body) => request("/sales-orders", { method: "POST", body }),
  updateOrder: (id, body) => request(`/sales-orders/${id}`, { method: "PATCH", body }),

  inventory: (params) => request(`/inventory${qs(params)}`),

  purchases: (params) => request(`/purchase-requests${qs(params)}`),
  createPurchase: (body) => request("/purchase-requests", { method: "POST", body }),
  updatePurchaseStatus: (id, body) => request(`/purchase-requests/${id}/status`, { method: "PATCH", body }),

  suggestions: () => request("/agent/suggestions"),
  history: (sessionId) => request(`/agent/sessions/${encodeURIComponent(sessionId)}/history`),
  clearHistory: (sessionId) =>
    request(`/agent/sessions/${encodeURIComponent(sessionId)}/history`, { method: "DELETE" }),
  memory: () => request("/agent/memory"),
};

export async function streamChat({ sessionId, message, onEvent, signal }) {
  const response = await fetch(`${BASE}/agent/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
    signal,
  });
  if (!response.ok || !response.body) {
    throw new Error(`エージェントに接続できませんでした（${response.status}）`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let index = buffer.indexOf("\n\n");
    while (index >= 0) {
      const raw = buffer.slice(0, index);
      buffer = buffer.slice(index + 2);
      const event = parseEvent(raw);
      if (event) onEvent(event);
      index = buffer.indexOf("\n\n");
    }
  }
}

function parseEvent(raw) {
  const lines = raw.split("\n");
  let eventName = "message";
  const dataLines = [];
  for (const line of lines) {
    if (line.startsWith("event:")) eventName = line.slice(6).trim();
    else if (line.startsWith("data:")) dataLines.push(line.slice(5).trim());
  }
  if (!dataLines.length) return null;
  try {
    return { event: eventName, data: JSON.parse(dataLines.join("\n")) };
  } catch (_) {
    return { event: eventName, data: {} };
  }
}

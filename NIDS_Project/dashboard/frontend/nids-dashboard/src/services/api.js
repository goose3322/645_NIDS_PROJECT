// services/api.js



async function fetchApi(endpoint) {
  const response = await fetch(endpoint);

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }

  return response.json();
}

export function getTrafficStats() {
  return fetchApi("/traffic-stats");
}

export function getAlertStats() {
  return fetchApi("/alert-stats");
}

export function getAlerts({ severity = "", limit = 50 } = {}) {
  const params = new URLSearchParams({ limit: String(limit) });

  if (severity) {
    params.set("severity", severity);
  }

  return fetchApi(`/alerts?${params.toString()}`);
}

export async function getDashboardStats() {
    return fetchApi("/dashboard-stats");
}
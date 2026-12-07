// services/api.js

const API_URL = "http://127.0.0.1:5000";



async function fetchApi(endpoint) {
  const response = await fetch(`${API_URL}${endpoint}`);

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

export async function getDashboardStats() {
    return fetchApi("/dashboard-stats");
}
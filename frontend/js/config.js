// Set window.API_BASE_URL before loading main.js when deploying frontend separately
// (e.g. "https://design-assistant-api.onrender.com"). Leave empty for same-origin / Nginx proxy.
const rawBase = typeof window !== "undefined" && window.API_BASE_URL ? String(window.API_BASE_URL) : "";

export const API_BASE_URL = rawBase.replace(/\/+$/, "");

import { API_BASE_URL } from "./config.js";

async function parseError(res) {
  let detail = "";
  try {
    const body = await res.json();
    if (typeof body.detail === "string") {
      detail = body.detail;
    } else if (Array.isArray(body.detail) && body.detail[0]?.msg) {
      detail = body.detail[0].msg;
    }
  } catch {
    // Response body is not JSON (e.g. plain-text 500).
  }

  if (detail) return detail;
  if (res.status === 429) return "Too many requests. Please wait a minute and try again.";
  if (res.status === 413) return "Input code exceeds the 30 KB size limit.";
  if (res.status === 422) return "Please enter a valid description (at least 3 characters).";
  if (res.status >= 500) return "The design service hit a temporary error. Please try again.";
  return `Request failed (${res.status}).`;
}

async function postJson(path, payload) {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export function generateDesign(prompt) {
  return postJson("/api/generate", { prompt });
}

export function editDesign(prompt, html, css) {
  return postJson("/api/edit", { prompt, html, css });
}

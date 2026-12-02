export function renderPreview(iframe, html, css) {
  iframe.srcdoc = `<style>${css}</style>${html}`;
}

export function setPreviewWidth(iframe, width) {
  iframe.style.width = width;
}

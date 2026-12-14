const PREVIEW_FONTS_LINK =
  'https://fonts.googleapis.com/css2?family=Lora:wght@400;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&family=Syne:wght@700;800&display=swap';
const PREVIEW_ICONS_LINK =
  'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css';

let activeSrcdoc = "";
let allowNextLoad = false;
let guardAttached = false;

function attachNavigationGuard(iframe) {
  if (guardAttached) return;
  guardAttached = true;

  iframe.addEventListener("load", () => {
    if (allowNextLoad) {
      allowNextLoad = false;
      return;
    }
    // If a link/form click inside the preview navigated the iframe (e.g. href="/"), restore srcdoc.
    if (activeSrcdoc) {
      allowNextLoad = true;
      iframe.srcdoc = activeSrcdoc;
    }
  });
}

export function renderPreview(iframe, html, css) {
  attachNavigationGuard(iframe);
  activeSrcdoc = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <base target="_blank">
  <link rel="stylesheet" href="${PREVIEW_FONTS_LINK}">
  <link rel="stylesheet" href="${PREVIEW_ICONS_LINK}">
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    body { margin: 0; }
${css}
  </style>
</head>
<body>
${html}
</body>
</html>`;
  allowNextLoad = true;
  iframe.srcdoc = activeSrcdoc;
}

export function setPreviewWidth(iframe, width) {
  iframe.style.width = width;
}

const PREVIEW_FONTS_LINK =
  'https://fonts.googleapis.com/css2?family=Lora:wght@400;600&family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap';

export function renderPreview(iframe, html, css) {
  iframe.srcdoc = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="${PREVIEW_FONTS_LINK}">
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
}

export function setPreviewWidth(iframe, width) {
  iframe.style.width = width;
}

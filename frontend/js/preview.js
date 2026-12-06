export function renderPreview(iframe, html, css) {
  iframe.srcdoc = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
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

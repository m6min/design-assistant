// temporary seasonal snow overlay.
// to remove after winter: delete this file and its <script> tag in index.html / showcase.html.

if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  Object.assign(canvas.style, {
    position: "fixed",
    inset: "0",
    width: "100%",
    height: "100%",
    pointerEvents: "none",
    zIndex: "9999",
  });
  document.body.appendChild(canvas);

  const ctx = canvas.getContext("2d");
  const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
  let width = 0;
  let height = 0;
  let rafId = 0;

  const count = window.innerWidth < 640 ? 22 : 38;
  const flakes = Array.from({ length: count }, () => ({
    x: Math.random() * window.innerWidth,
    y: Math.random() * window.innerHeight,
    r: 1.4 + Math.random() * 2.2,
    vy: 0.45 + Math.random() * 0.75,
    vx: (Math.random() - 0.5) * 0.35,
    phase: Math.random() * Math.PI * 2,
  }));

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function frame() {
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = darkQuery.matches
      ? "rgba(237, 243, 232, 0.45)"
      : "rgba(40, 43, 40, 0.18)";

    for (const f of flakes) {
      f.y += f.vy;
      f.x += f.vx + Math.sin(f.y * 0.012 + f.phase) * 0.25;
      if (f.y > height + 6) {
        f.y = -6;
        f.x = Math.random() * width;
      }
      if (f.x > width + 6) f.x = -6;
      if (f.x < -6) f.x = width + 6;

      ctx.beginPath();
      ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
      ctx.fill();
    }
    rafId = requestAnimationFrame(frame);
  }

  function syncVisibility() {
    if (document.hidden) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    } else if (!rafId) {
      rafId = requestAnimationFrame(frame);
    }
  }

  resize();
  window.addEventListener("resize", resize, { passive: true });
  document.addEventListener("visibilitychange", syncVisibility);
  rafId = requestAnimationFrame(frame);
}

import { editDesign, generateDesign } from "./api.js";
import { renderPreview, setPreviewWidth } from "./preview.js";

const landing = document.getElementById("landing");
const workspace = document.getElementById("workspace");
const backHomeBtn = document.getElementById("back-home");

const panelHeading = document.getElementById("panel-heading");
const panelDesc = document.getElementById("panel-desc");
const form = document.getElementById("design-form");
const promptInput = document.getElementById("prompt");
const charCount = document.getElementById("char-count");
const examplesEl = document.getElementById("prompt-examples");
const editFields = document.getElementById("edit-fields");
const submitBtn = document.getElementById("submit-btn");
const statusEl = document.getElementById("status");

const emptyState = document.getElementById("empty-state");
const previewStage = document.getElementById("preview-stage");
const preview = document.getElementById("preview");
const codeStage = document.getElementById("code-stage");
const codeOutput = document.getElementById("code-output");
const viewportControls = document.getElementById("viewport-controls");

const copyBtn = document.getElementById("copy-btn");
const downloadBtn = document.getElementById("download-btn");
const editResultBtn = document.getElementById("edit-result-btn");

const warningsBox = document.getElementById("warnings-box");
const warningsList = document.getElementById("warnings-list");
const metaGrid = document.getElementById("meta-grid");
const decisionsEl = document.getElementById("decisions");
const sourcesEl = document.getElementById("sources");
const assumptionsCard = document.getElementById("assumptions-card");
const assumptionsEl = document.getElementById("assumptions");

let mode = "generate";
let activeView = "preview";
let lastResult = null;

function updateCharCount() {
  charCount.textContent = `${promptInput.value.length} / 2000`;
}

function setMode(nextMode) {
  mode = nextMode;
  const isEdit = mode === "edit";

  document.querySelectorAll(".tab").forEach((t) => {
    const active = t.dataset.mode === mode;
    t.classList.toggle("active", active);
    t.setAttribute("aria-selected", String(active));
  });

  editFields.hidden = !isEdit;
  examplesEl.hidden = isEdit;
  panelHeading.textContent = isEdit ? "Edit existing code" : "Create from scratch";
  panelDesc.textContent = isEdit
    ? "Paste your HTML/CSS and describe how to refine it while preserving content."
    : "Describe the page or component you want to generate.";
  submitBtn.textContent = isEdit ? "Refine design" : "Generate design";
}

function setView(nextView) {
  activeView = nextView;
  document.querySelectorAll("[data-view]").forEach((btn) => {
    const active = btn.dataset.view === activeView;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-selected", String(active));
  });

  viewportControls.hidden = activeView !== "preview";
  if (!lastResult) return;

  if (activeView === "preview") {
    previewStage.hidden = false;
    codeStage.hidden = true;
  } else {
    previewStage.hidden = true;
    codeStage.hidden = false;
    codeOutput.textContent = activeView === "html" ? lastResult.html : lastResult.css;
  }
}

function openWorkspace(initialMode) {
  setMode(initialMode);
  landing.hidden = true;
  workspace.hidden = false;
  promptInput.focus();
}

function renderResult(data) {
  lastResult = data;
  emptyState.hidden = true;
  copyBtn.disabled = false;
  downloadBtn.disabled = false;
  editResultBtn.disabled = false;

  renderPreview(preview, data.html, data.css);
  setView(activeView);

  // Warnings
  if (data.warnings && data.warnings.length > 0) {
    warningsBox.hidden = false;
    warningsList.replaceChildren(
      ...data.warnings.map((w) => {
        const li = document.createElement("li");
        li.textContent = w;
        return li;
      })
    );
  } else {
    warningsBox.hidden = true;
  }

  // Decisions
  decisionsEl.replaceChildren(
    ...data.decisions.map((d) => {
      const li = document.createElement("li");
      li.className = "decision-item";

      const text = document.createElement("div");
      text.textContent = d.description;
      li.appendChild(text);

      const badges = document.createElement("div");
      badges.className = "decision-badges";

      if (d.design_choice || !d.source_ids || d.source_ids.length === 0) {
        const b = document.createElement("span");
        b.className = "badge";
        b.textContent = "Design choice";
        badges.appendChild(b);
      } else {
        d.source_ids.forEach((sid) => {
          const b = document.createElement("span");
          b.className = "badge badge--accent";
          b.textContent = sid;
          badges.appendChild(b);
        });
      }

      li.appendChild(badges);
      return li;
    })
  );

  // Sources
  if (data.sources && data.sources.length > 0) {
    sourcesEl.replaceChildren(
      ...data.sources.map((s) => {
        const li = document.createElement("li");
        const a = document.createElement("a");
        a.className = "source-link";
        a.href = s.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = `${s.title} (${s.id})`;
        li.appendChild(a);
        return li;
      })
    );
  } else {
    const li = document.createElement("li");
    li.textContent = "No external guidelines cited.";
    sourcesEl.replaceChildren(li);
  }

  // Assumptions
  if (data.assumptions && data.assumptions.length > 0) {
    assumptionsCard.hidden = false;
    assumptionsEl.replaceChildren(
      ...data.assumptions.map((a) => {
        const li = document.createElement("li");
        li.textContent = a;
        return li;
      })
    );
  } else {
    assumptionsCard.hidden = true;
  }

  metaGrid.hidden = false;
}

// Event bindings
document.querySelectorAll("[data-launch]").forEach((btn) => {
  btn.addEventListener("click", () => openWorkspace(btn.dataset.launch));
});

backHomeBtn.addEventListener("click", () => {
  workspace.hidden = true;
  landing.hidden = false;
});

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => setMode(tab.dataset.mode));
});

document.querySelectorAll("[data-view]").forEach((btn) => {
  btn.addEventListener("click", () => setView(btn.dataset.view));
});

document.querySelectorAll("[data-width]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("[data-width]").forEach((b) => b.classList.toggle("active", b === btn));
    setPreviewWidth(preview, btn.dataset.width);
  });
});

document.querySelectorAll("[data-example]").forEach((chip) => {
  chip.addEventListener("click", () => {
    promptInput.value = chip.dataset.example;
    updateCharCount();
    promptInput.focus();
  });
});

promptInput.addEventListener("input", updateCharCount);

copyBtn.addEventListener("click", async () => {
  if (!lastResult) return;
  const text =
    activeView === "css"
      ? lastResult.css
      : activeView === "html"
        ? lastResult.html
        : `<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<style>\n${lastResult.css}\n</style>\n</head>\n<body>\n${lastResult.html}\n</body>\n</html>`;
  await navigator.clipboard.writeText(text);
  const copyIcon = copyBtn.querySelector(".icon-copy");
  const checkIcon = copyBtn.querySelector(".icon-check");
  copyIcon.hidden = true;
  checkIcon.hidden = false;
  copyBtn.classList.add("is-copied");
  copyBtn.setAttribute("aria-label", "Copied");
  setTimeout(() => {
    copyIcon.hidden = false;
    checkIcon.hidden = true;
    copyBtn.classList.remove("is-copied");
    copyBtn.setAttribute("aria-label", "Copy code");
  }, 1400);
});

downloadBtn.addEventListener("click", () => {
  if (!lastResult) return;
  const fontsLink =
    "https://fonts.googleapis.com/css2?family=Lora:wght@400;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&family=Syne:wght@700;800&display=swap";
  const iconsLink =
    "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css";
  const fullHtml = `<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <title>Generated Design</title>\n  <link rel="stylesheet" href="${fontsLink}">\n  <link rel="stylesheet" href="${iconsLink}">\n  <style>\n${lastResult.css}\n  </style>\n</head>\n<body>\n${lastResult.html}\n</body>\n</html>\n`;
  const blob = new Blob([fullHtml], { type: "text/html;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "design.html";
  a.click();
  URL.revokeObjectURL(url);
});

editResultBtn.addEventListener("click", () => {
  if (!lastResult) return;
  form.html.value = lastResult.html;
  form.css.value = lastResult.css;
  setMode("edit");
  promptInput.value = "";
  updateCharCount();
  promptInput.focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submitBtn.disabled = true;
  statusEl.classList.remove("is-error");
  statusEl.textContent = "Generating...";
  try {
    const data =
      mode === "edit"
        ? await editDesign(form.prompt.value, form.html.value, form.css.value)
        : await generateDesign(form.prompt.value);

    renderResult(data);
    statusEl.textContent = "";
  } catch (err) {
    statusEl.classList.add("is-error");
    statusEl.textContent = err.message;
  } finally {
    submitBtn.disabled = false;
  }
});

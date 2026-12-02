import { editDesign, generateDesign } from "./api.js";
import { renderPreview, setPreviewWidth } from "./preview.js";

const form = document.getElementById("design-form");
const editFields = document.getElementById("edit-fields");
const statusEl = document.getElementById("status");
const preview = document.getElementById("preview");
const decisionsEl = document.getElementById("decisions");
const sourcesEl = document.getElementById("sources");

let mode = "generate";

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    mode = tab.dataset.mode;
    document.querySelectorAll(".tab").forEach((t) => {
      const active = t === tab;
      t.classList.toggle("active", active);
      t.setAttribute("aria-selected", String(active));
    });
    editFields.hidden = mode !== "edit";
  });
});

document.querySelectorAll("[data-width]").forEach((btn) => {
  btn.addEventListener("click", () => setPreviewWidth(preview, btn.dataset.width));
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Generating...";
  try {
    const data =
      mode === "edit"
        ? await editDesign(form.prompt.value, form.html.value, form.css.value)
        : await generateDesign(form.prompt.value);

    renderPreview(preview, data.html, data.css);

    decisionsEl.replaceChildren(
      ...data.decisions.map((d) => {
        const p = document.createElement("p");
        p.textContent = d.description;
        return p;
      })
    );

    sourcesEl.replaceChildren(
      ...data.sources.map((s) => {
        const a = document.createElement("a");
        a.href = s.url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = s.title;
        return a;
      })
    );
    statusEl.textContent = "";
  } catch (err) {
    statusEl.textContent = err.message;
  }
});

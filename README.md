[![Live Demo](https://img.shields.io/badge/Live_Demo-Try_Now-F3F983?style=for-the-badge&logo=vercel&logoColor=282B28&labelColor=282B28)](https://design-assistant-demo-lake.vercel.app)
[![Showcase](https://img.shields.io/badge/Benchmarks_%26-Showcase-EDF3E8?style=for-the-badge&labelColor=282B28)](https://design-assistant-demo-lake.vercel.app/showcase.html)
[![CI](https://github.com/m6min/design-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/m6min/design-assistant/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-282B28?logo=python&logoColor=F3F983)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL + pgvector](https://img.shields.io/badge/PostgreSQL_16-pgvector-336791?logo=postgresql&logoColor=white)](https://github.com/pgvector/pgvector)
[![Quick Start](https://img.shields.io/badge/Jump_to-Quick_Start-F3F983?labelColor=282B28)](#quick-start)

# Design Assistant

**Design Assistant** is a Retrieval-Augmented Generation (RAG) web application that turns natural-language prompts into clean, accessible HTML & CSS—or refines existing code—while explaining every design decision with cited UI/UX guidelines.

Instead of relying purely on an LLM's ungrounded defaults, it retrieves applicable rules from a curated knowledge base of **225 design principles** using hybrid search (PostgreSQL Full-Text Search + `pgvector` semantic similarity + Reciprocal Rank Fusion).

## Why I Built This

I built this project to genuinely understand how a RAG system works under the hood—from embedding real guidelines to combining keyword and vector search, measuring retrieval quality with metrics like `Recall@k`, and adding practical guardrails—by shipping a focused, useful tool from scratch in plain Python instead of hiding the logic behind heavy frameworks.

---

## Key Features

- **Two Workflows:** Generate a focused page/section from scratch (**Create new**) or improve existing markup without losing content (**Edit code**).
- **Hybrid RAG Search:** Combines PostgreSQL `tsvector` keyword search (GIN index) with local 384-dim `BAAI/bge-small-en-v1.5` embeddings (`pgvector` HNSW index), fused via **Reciprocal Rank Fusion (RRF)** and deduplicated by cosine similarity groups.
- **No Black-Box RAG Frameworks:** Orchestrated in ~60 lines of plain, testable Python—no LangChain or LlamaIndex overhead.
- **Automated Output Guardrails:**
  - Strips hallucinated citations so only genuinely retrieved sources are shown.
  - Flags `<script>` tags, inline event handlers (`onclick`), and `javascript:` URLs.
  - Verifies that `href`, `id`, `name`, `alt`, and `aria-*` attributes are preserved in edit mode.
  - Protects API quota with an in-memory sliding-window rate limiter.
- **Safe Live Workspace:** Vanilla HTML/CSS/JS frontend featuring an isolated `<iframe sandbox>` preview (no script execution), mobile (`375px`) & desktop viewport toggle, raw HTML/CSS inspector, one-click copy, standalone `.html` download, and instant *"Edit this result"* handoff.

---

## How It Works

```mermaid
flowchart LR
    A["User Prompt (+ Optional HTML/CSS)"] --> B["1. Brief & Search Topics (LLM + Pydantic)"]
    B --> C["2. Hybrid Search (FTS + pgvector)"]
    C --> D["3. RRF Fusion + Group Dedupe + Selector"]
    D --> E["4. Grounded HTML/CSS Codegen (LLM)"]
    E --> F["5. Automated Validation Checks"]
    F --> G["Isolated Sandbox Preview + Cited Sources"]
```

1. **Structured Brief:** The first LLM call parses the user's intent into a validated `DesignBrief` and generates 4–6 English search topics.
2. **Hybrid Retrieval & Selection:** Both keyword (`FTSRetriever`) and semantic (`VectorRetriever`) results are merged with RRF (`k = 60`), deduplicated by `group_id`, and filtered so system-specific style preferences do not crowd out core accessibility and layout rules.
3. **Grounded Generation & Retry:** The second LLM call produces `GeneratedDesign` (`html`, `css`, `decisions`, `source_ids`, `assumptions`). Malformed JSON triggers at most **one** controlled validation retry.
4. **Verification:** Automated checks inspect the output before returning it to the browser's `<iframe sandbox>`.

---

## Retrieval Evaluation

Evaluated across a benchmark of keyword and synonym/paraphrase UI queries ([`backend/eval/retrieval_eval.json`](backend/eval/retrieval_eval.json)) over 225 indexed principles:

| Strategy | Recall@1 | Recall@3 | Recall@5 | Recall@10 | Avg Latency (ms) | Missed Queries |
|---|---:|---:|---:|---:|---:|---|
| PostgreSQL FTS (`tsvector`) | 65.0% | 75.0% | 75.0% | 75.0% | 37.4 | `q-01`, `q-02`, `q-10` |
| `pgvector` (`bge-small-en-v1.5`) | 75.0% | 80.0% | 95.0% | 100.0% | 71.4 | None |
| **Hybrid (FTS + Vector + RRF)** | **75.0%** | **85.0%** | **100.0%** | **100.0%** | **85.1** | **None** |

**Takeaway:** Pure keyword search is fast (`16.1 ms`) but misses paraphrased queries (e.g., *"comfortable reading width"* for *line length*, or *"phones"* for *small screens*). Combining FTS and `pgvector` with RRF lifts both **Recall@5** and **Recall@10** to **100%** while keeping retrieval under `70 ms` on CPU.

Reproduce locally (uses zero LLM API tokens):

```bash
cd backend
uv run python -m eval.run_eval
```

---

## Quick Start

### Prerequisites
- **Python 3.12+** and [**uv**](https://docs.astral.sh/uv/)
- **Docker** (for PostgreSQL 16 + `pgvector`)
- Optional: a [Groq API key](https://console.groq.com/) (or keep `LLM_PROVIDER=fake` to test the full UI and API offline with zero cost)

### Option A — Local Development (Recommended)

```bash
# 1. Start PostgreSQL + pgvector
docker compose up -d db

# 2. Configure environment and install dependencies
cd backend
cp .env.example .env
uv sync --extra dev --extra ingest

# 3. Run database migrations and load the 225 curated principles
uv run alembic upgrade head
uv run python -m ingest.load
uv run python -m ingest.dedupe

# 4. Start the server (serves both API and frontend in development)
uv run uvicorn app.main:app --reload
```

- **Web UI:** http://localhost:8000
- **Interactive API Docs:** http://localhost:8000/docs

To switch from the offline fake model to real generation, edit `backend/.env`:

```env
LLM_PROVIDER=groq
LLM_MODEL=openai/gpt-oss-120b
LLM_API_KEY=gsk_your_key_here
RETRIEVER=hybrid
```

### Option B — One-Command Docker Compose

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

Docker Compose waits for PostgreSQL (`pg_isready`), automatically runs Alembic migrations, loads and deduplicates all 225 principles, and starts both services:

- **Frontend (Nginx + `/api` proxy):** http://localhost:8080
- **Benchmarks & Showcase:** http://localhost:8080/showcase.html
- **Backend API:** http://localhost:8000/docs

### CLI Usage

You can also generate or refine standalone HTML files directly from the terminal without starting the web server:

```bash
cd backend
uv run design-assistant generate "Create a minimal coffee hero section" -o hero.html
uv run design-assistant edit "Improve spacing and contrast" --html hero.html -o refined.html
```

---

## Knowledge Base Sources

All principles are stored in English with explicit source URLs, applicability conditions, and SHA-256 content hashes for idempotent updates:

| Source Family | Coverage | License |
|---|---|---|
| **GOV.UK Design System** | Typography scale, headings, paragraphs, layout, spacing, color contrast | OGL v3.0 / MIT |
| **U.S. Web Design System (USWDS)** | Accessible cards, buttons, forms, inline validation | Public Domain |
| **Editorial Guidelines** | 60-30-10 color balance, layout archetypes, domain palettes, mobile touch targets | Project Original |

---

## Repository Layout

```text
design-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, dev StaticFiles
│   │   ├── cli.py               # argparse CLI (generate / edit -> standalone HTML)
│   │   ├── pipeline.py          # brief -> retrieval -> selector -> codegen -> checks
│   │   ├── api/                 # /api/health, /api/generate, /api/edit
│   │   ├── core/                # config, Groq/Fake LLM client, DB session, rate limiter
│   │   ├── models/              # SQLAlchemy PrincipleRecord (TSVECTOR + Vector(384))
│   │   ├── schemas/             # Pydantic schemas for brief, principles, and output
│   │   ├── retrieval/           # FTS, pgvector, RRF, group dedupe, local embeddings
│   │   ├── generation/          # brief extractor, principle selector, codegen, prompts/
│   │   └── validation/          # XSS/script, hallucinated source, and preservation checks
│   ├── ingest/                  # fetch, extract, dedupe, idempotent load, sources.yaml
│   ├── data/                    # extracted_principles.json & editorial_principles.json
│   ├── eval/                    # Recall@k benchmark dataset and runner
│   ├── migrations/              # Alembic migrations (pgvector + GIN & HNSW indexes)
│   └── tests/                   # Isolated unit & API tests (zero external API calls)
├── frontend/                    # Framework-free HTML/CSS/JS + isolated <iframe sandbox>
└── docker-compose.yml
```

---

## Running Tests & Linter

Tests automatically override the pipeline with `FakeLLMClient` and `FakeRetriever`, so running `pytest` never consumes LLM quota:

```bash
cd backend
uv run ruff check .
uv run python -m pytest
```

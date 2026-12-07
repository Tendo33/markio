<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/hero-light.svg">
  <img alt="markio" src="docs/assets/hero-light.svg" width="100%">
</picture>

<br/>

<p><strong>API-first document parsing platform built with FastAPI, Docling, and MinerU 4 for converting documents, web pages, and bio files to Markdown.</strong></p>

<p>
  <a href="markio/__init__.py"><img src="https://img.shields.io/badge/version-v0.2.0--alpha-10B981?style=flat-square&labelColor=18181B" alt="Version v0.2.0-alpha" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11%2B-27272A?style=flat-square&labelColor=18181B&logo=python&logoColor=E4E4E7" alt="Python 3.11+" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/stack-FastAPI%20%C2%B7%20Vue%203-27272A?style=flat-square&labelColor=18181B&logo=fastapi&logoColor=E4E4E7" alt="FastAPI and Vue 3" /></a>
  <a href="https://github.com/opendatalab/MinerU"><img src="https://img.shields.io/badge/engines-Docling%20%C2%B7%20MinerU%204-27272A?style=flat-square&labelColor=18181B" alt="Docling and MinerU 4" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-3F3F46?style=flat-square&labelColor=18181B" alt="MIT License" /></a>
</p>

<p>
  <a href="#quick-start">Quick Start</a> &nbsp;&middot;&nbsp;
  <a href="#capabilities">Capabilities</a> &nbsp;&middot;&nbsp;
  <a href="#console-preview">Console</a> &nbsp;&middot;&nbsp;
  <a href="#common-workflows">Workflows</a> &nbsp;&middot;&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;&middot;&nbsp;
  <a href="#reference">Reference</a>
</p>

<sub><strong>English</strong> &nbsp;·&nbsp; <a href="README_en.md">简体中文</a></sub>

</div>

<br/>

> [!NOTE]
> **Alpha status (`v0.2.0`):** Markio is suitable for internal environments, staged rollouts, and API integration work, and is not positioned as a fully hardened GA platform yet. Its primary web UI is the Vue 3 console mounted at `/console` (with an optional Gradio preview workflow), backed by an in-memory task queue by default and optional Redis persistence.

## Capabilities

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>01 · Multi-Format Parsing</h3>
      Converts PDF, DOC/DOCX, PPT/PPTX, XLSX, HTML, EPUB, image OCR, URLs, FASTA, and GenBank inputs into Markdown via Docling, MinerU 4, pypandoc, and BioPython, with auto-dispatch at <code>/v1/parse_file</code>.
    </td>
    <td width="50%" valign="top">
      <h3>02 · Sync API &amp; Async Task Queue</h3>
      Exposes synchronous <code>/v1/parse_*</code> routes alongside priority-aware <code>/v1/tasks/*</code> background queues. Runs on an in-memory queue locally with zero external dependencies, or switches to Redis via <code>TASK_QUEUE_BACKEND=redis</code>.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>03 · Local &amp; Remote CLI / SDK</h3>
      Ships the <code>markio</code> Typer CLI and async <code>MarkioSDK</code> for Python. Run parsers directly in-process or point the exact same client at a remote Markio server using <code>--api-base-url</code> and a Bearer JWT.
    </td>
    <td width="50%" valign="top">
      <h3>04 · Vue 3 Operations Console</h3>
      Served same-origin by FastAPI at <code>/console</code> (built with Vue 3, Pinia, Tailwind CSS 4, and Vite into <code>markio/webapp</code>). Submit files with format-aware options and monitor per-state counts, latency, and recent tasks.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>05 · JWT Auth &amp; Shared URL Safety</h3>
      Enforces <code>Authorization: Bearer &lt;JWT&gt;</code> on every <code>/v1/*</code> route with owner-scoped task dashboards and admin-only queue controls. Local, SDK, and remote URL fetching share SSRF protections, domain allowlists, and IP pinning.
    </td>
    <td width="50%" valign="top">
      <h3>06 · MinerU 4 &amp; Optional MCP</h3>
      Supports MinerU 4 <code>pipeline</code> (basic tier) and local or remote OpenAI-compatible VLM engines (standard tier) with CPU/ONNX fallback. Optionally mounts MCP endpoints via <code>ENABLE_MCP=true</code>.
    </td>
  </tr>
</table>

## Console Preview

The Vue 3 console handles drag-and-drop document submission, format-aware options, and real-time queue observability:

<table>
  <tr>
    <td width="50%" valign="top" align="center">
      <img src="docs/screenshots/dashboard.webp" alt="Console dashboard showing task state counts, average and P95 duration, and recent tasks" width="100%" />
      <br/>
      <sub><strong>Dashboard</strong> — per-state task counters, average &amp; P95 duration, and owner-scoped recent jobs.</sub>
    </td>
    <td width="50%" valign="top" align="center">
      <img src="docs/screenshots/submit.webp" alt="Task submission page with drag-and-drop upload, priority, output directory, and PDF-only options" width="100%" />
      <br/>
      <sub><strong>Submit Task</strong> — drag-and-drop upload, queue priority, output directory, and conditional PDF options.</sub>
    </td>
  </tr>
</table>

## Quick Start

### Prerequisites

- Python `3.11+` with [`uv`](https://docs.astral.sh/uv/) recommended
- Node.js `18+` and `pnpm` for building the Vue console
- Optional: Docker + Docker Compose, LibreOffice (for legacy `.doc` / `.ppt`), Redis (for `TASK_QUEUE_BACKEND=redis`)

### 1. Local Backend Setup

```bash
git clone https://github.com/Tendo33/markio.git
cd markio

uv sync
uv pip install -e .

cp .env.example .env
# Set AUTH_JWT_SECRET in .env before starting
python markio/main.py
```

> [!IMPORTANT]
> `AUTH_JWT_SECRET` must be set in `.env` before the server starts — every `/v1/*` route validates HS256 Bearer tokens. Once running, API docs are available at `http://localhost:8000/docs` and health checks at `http://localhost:8000/healthz`.

### 2. Build the Vue Console

FastAPI serves the Vue SPA at `/console` only after frontend build assets are emitted to `markio/webapp`:

```bash
pnpm --prefix frontend install
pnpm --prefix frontend run build
```

Open `http://localhost:8000/console`. If `markio/webapp` is missing, `/console` intentionally renders a diagnostic fallback page rather than a broken SPA shell.

### 3. Docker Compose (API + Console + Internal Redis)

```bash
export AUTH_JWT_SECRET="<strong-random-secret>"
export REDIS_PASSWORD="<redis-password>"
docker compose up -d
```

Compose keeps Redis internal-only and serves same-origin traffic (`/v1/*` and `/console` on port `8000`). The runtime image is based on `nvidia/cuda:13.0.2-cudnn-runtime-ubuntu24.04` with MinerU `--tier standard` models baked into `/root/.mineru` (`MINERU_MODEL_SOURCE=local`). Pass `--build-arg INSTALL_MODELS=0` to skip model download at build time.

## Common Workflows

### REST API

```bash
# Sync parse with automatic format dispatch
curl -X POST "http://localhost:8000/v1/parse_file" \
  -H "Authorization: Bearer <YOUR_JWT>" \
  -F "file=@./sample.docx"

# Parse a web page
curl -X POST "http://localhost:8000/v1/parse_url?url=https://example.com" \
  -H "Authorization: Bearer <YOUR_JWT>"

# Submit an async parsing task
curl -X POST "http://localhost:8000/v1/tasks/submit" \
  -H "Authorization: Bearer <YOUR_JWT>" \
  -F "file=@./sample.pdf" \
  -F "parse_method=auto" \
  -F "lang=ch" \
  -F "priority=5"

# Query tasks, owner-scoped dashboard, and admin queue health
curl -H "Authorization: Bearer <YOUR_JWT>" "http://localhost:8000/v1/tasks?page=1&page_size=20"
curl -H "Authorization: Bearer <YOUR_JWT>" "http://localhost:8000/v1/tasks/dashboard"
curl -H "Authorization: Bearer <ADMIN_JWT>" "http://localhost:8000/v1/tasks/queue"
```

### CLI &amp; Python SDK

```bash
# Local CLI mode (after editable install)
markio pdf ./sample.pdf --method auto
markio docx ./sample.docx --save
markio url https://example.com

# Remote CLI mode against a running server
markio --api-base-url http://localhost:8000 --token <YOUR_JWT> pdf ./sample.pdf --save
```

```python
import asyncio
from markio.sdk.markio_sdk import MarkioSDK

async def main():
    # Local in-process mode (add api_base_url + token for remote mode)
    sdk = MarkioSDK(output_dir="outputs")
    result = await sdk.parse_pdf("sample.pdf", parse_method="auto")
    print(result["content"][:500])

asyncio.run(main())
```

> [!TIP]
> Set `MARKIO_API_BASE_URL` and `MARKIO_API_TOKEN` in your shell environment to switch both the `markio` CLI and `MarkioSDK` into remote API mode without passing flags on every invocation.

## Architecture

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#18181B', 'primaryTextColor': '#F4F4F5', 'primaryBorderColor': '#3F3F46', 'lineColor': '#71717A', 'secondaryColor': '#27272A', 'tertiaryColor': '#09090B', 'fontFamily': 'ui-sans-serif, system-ui, sans-serif'}}}%%
flowchart LR
    A["Clients (REST / SDK / CLI / Console)"] --> B["FastAPI App + JWT Auth"]
    B --> C["Sync Routers (/v1/parse_*)"]
    B --> D["Async Queue (/v1/tasks/*)"]
    B --> E["Vue SPA Mount (/console)"]
    C --> F["Parser Registry + Request Guards"]
    D --> H["Task Manager (Memory or Redis)"]
    F --> G["Docling / MinerU 4 / URL / Bio Parsers"]
    H --> G
    H -.-> I["Redis Store & Cache (Optional)"]

    classDef surface fill:#18181B,stroke:#3F3F46,color:#F4F4F5,stroke-width:1.2px
    classDef accent fill:#10B981,stroke:#10B981,color:#FFFFFF,stroke-width:1.2px
    class A,C,D,E,F,H,I surface
    class B,G accent
```

## Reference

<details>
<summary><strong>Supported Input Formats &amp; Endpoints</strong></summary>

| Input | Dedicated Endpoint | Auto-Dispatch via `/v1/parse_file` |
|---|---|---|
| PDF | `/v1/parse_pdf_file` | Yes |
| DOC / DOCX | `/v1/parse_doc_file`, `/v1/parse_docx_file` | Yes |
| PPT / PPTX | `/v1/parse_ppt_file`, `/v1/parse_pptx_file` | Yes |
| XLSX | `/v1/parse_xlsx_file` | Yes |
| HTML / HTM | `/v1/parse_html_file` | Yes |
| EPUB | `/v1/parse_epub_file` | Yes |
| Image OCR | `/v1/parse_image_file` | Yes |
| URL | `/v1/parse_url` | No |
| FASTA | `/v1/parse_fasta_file` | No |
| GenBank | `/v1/parse_genbank_file` | No |

</details>

<details>
<summary><strong>Configuration &amp; Environment Variables</strong></summary>

Core configuration is loaded from `.env` via `markio/settings/config_model.py`:

| Variable | Default | Purpose |
|---|---|---|
| `AUTH_JWT_SECRET` | `""` | Required HS256 JWT secret for all `/v1/*` routes |
| `AUTH_JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `CORS_ALLOW_ORIGINS` | `""` | Comma-separated origins; empty enforces same-origin only |
| `PDF_PARSE_ENGINE` | `pipeline` | `pipeline`, `vlm-engine`, `hybrid-engine`, `vlm-http-client`, `hybrid-http-client` |
| `MINERU_DEVICE_MODE` | `cuda` | `cuda`, `cpu`, or `mps` |
| `MINERU_MODEL_SOURCE` | `auto` | `auto`, `huggingface`, `modelscope`, or `local` |
| `VLM_SERVER_URL` | `None` | Required endpoint URL for `*-http-client` PDF engines |
| `VLM_API_KEY` | `None` | Optional Bearer key for remote VLM servers |
| `REDIS_ENABLED` | `false` | Enables Redis caching and queue support |
| `TASK_QUEUE_BACKEND` | `memory` | `memory` or `redis` |
| `TASK_WORKER_COUNT` | `2` | Background async worker count |
| `TASK_MAX_UPLOAD_SIZE_BYTES` | `52428800` | Max async upload size (50 MB) |
| `TASK_PROCESSING_TIMEOUT_SECONDS` | `0` | Redis backend only: requeue stale `processing` tasks after timeout |
| `RATE_LIMIT_ENABLED` | `true` | Lightweight per-IP, per-route rate limiting |
| `RATE_LIMIT_TRUST_PROXY_HEADERS` | `false` | Trust `Forwarded` / `X-Forwarded-For` behind a controlled proxy |
| `ENABLE_MCP` | `false` | Mount MCP server endpoints |
| `MARKIO_API_BASE_URL` | `""` | Default remote API URL for CLI / SDK |
| `MARKIO_API_TOKEN` | `""` | Default Bearer JWT for CLI / SDK remote mode |

URL safety controls (`markio/parsers/url_parser.py`): `URL_FETCH_MODE` (`direct` / `jina_proxy`), `URL_PROXY_BASE`, `URL_REQUEST_TIMEOUT_SECONDS` (`30`), `URL_MAX_RESPONSE_BYTES` (`5242880`), `URL_BLOCK_PRIVATE_NETWORKS` (`true`), `URL_ALLOWED_DOMAINS`, `URL_MAX_REDIRECTS` (`3`).

For Redis deployment details, see [docs/REDIS_INTEGRATION.md](docs/REDIS_INTEGRATION.md).

</details>

<details>
<summary><strong>MinerU 4 &amp; GPU Runtime Notes</strong></summary>

- **Tier mapping:** PDF parsing uses MinerU 4's `MinerUParser` API. `pipeline` maps to the `basic` tier; `vlm-*` and `hybrid-*` map to the `standard` tier (local VLM engine is auto-selected, while `*-http-client` uses `VLM_SERVER_URL` and optional `VLM_API_KEY`). In MinerU 4, `vlm-engine` and `hybrid-engine` share the same `standard` tier and behave identically (likewise for the two `*-http-client` values).
- **GPU &amp; CPU fallback:** MinerU 4 / vLLM 0.28 pulls CUDA 13 PyTorch wheels; GPU hosts require NVIDIA driver `>= 580` (`580.95.05+` recommended for the CUDA 13.0.2 runtime image). Without a GPU, MinerU falls back to ONNX + llama.cpp automatically.
- **Pre-downloading models outside Docker:** Run `mineru-models-download --tier standard -s modelscope` (or `--tier basic` for pipeline-only) and set `MINERU_MODEL_SOURCE` to `auto`, `huggingface`, `modelscope`, or `local`.
- **MinerU 4 behavior changes:** Per-call OCR language is removed (`lang` is accepted for backward compatibility and ignored). Extracted images are saved under `<name>_artifacts/`; `_layout.pdf` and `_spans.pdf` debug overlays are no longer generated. Legacy `MINERU_MIN_BATCH_INFERENCE_SIZE` and `MINERU_VIRTUAL_VRAM_SIZE` settings are ignored.

</details>

<details>
<summary><strong>Security Baseline &amp; Known Boundaries</strong></summary>

**Security Baseline**

- **API Auth:** Every `/v1/*` route requires a valid JWT. Queue pause/resume and global queue status require `role=admin`. `/v1/tasks/dashboard` is strictly owner-scoped. The Vue console stores the user token in `localStorage` and treats expired or malformed tokens as unavailable.
- **MCP Behavior:** `/v1/mcp/*` and deprecated legacy `/mcp/*` routes return standard non-2xx FastAPI error envelopes on validation or parser failures; legacy `/mcp/*` routes emit deprecation headers.
- **URL Safety:** Shared across local parser, local SDK mode, and `/v1/parse_url` — restricts schemes to `http`/`https`, blocks private/loopback/link-local/multicast/reserved/unspecified IPs by default, enforces timeout/size/redirect caps, revalidates redirect targets, and pins resolved IPs in direct fetch mode.

**Known Boundaries**

- Currently in `alpha` (`v0.2.0`), not GA.
- Console authentication remains frontend token-based for now.
- FASTA and GenBank parsers do not yet have dedicated CLI subcommands or `MarkioSDK` wrappers; call `/v1/parse_fasta_file`, `/v1/parse_genbank_file`, or the parser modules directly.
- The fallback page at `/console` is intentional and signals missing frontend build output in `markio/webapp`.

</details>

<details>
<summary><strong>Documentation Map, Testing &amp; Project Layout</strong></summary>

**Documentation Guides**

| Topic | English | 中文 |
|---|---|---|
| CLI Usage | [docs/cli_usage.md](docs/cli_usage.md) | [docs/cli_usage_zh.md](docs/cli_usage_zh.md) |
| Python SDK | [docs/sdk_usage.md](docs/sdk_usage.md) | [docs/sdk_usage_zh.md](docs/sdk_usage_zh.md) |
| Vue Console | [docs/console_frontend.md](docs/console_frontend.md) | [docs/console_frontend_zh.md](docs/console_frontend_zh.md) |
| Biological Data Parsing | [docs/biological_data_parsing.md](docs/biological_data_parsing.md) | [docs/biological_data_parsing_zh.md](docs/biological_data_parsing_zh.md) |
| Redis Integration | [docs/REDIS_INTEGRATION.md](docs/REDIS_INTEGRATION.md) | — |
| Test Guide | [tests/README.md](tests/README.md) | — |

**Testing &amp; Verification**

```bash
uv run pytest                        # Default suite (skips live-marked tests)
uv run pytest -m live                # Tests requiring live external services
uv run ruff check .                  # Backend lint
pnpm --prefix frontend run build     # Type-check and build console into markio/webapp
pnpm --prefix frontend run test:e2e  # Build and run Playwright E2E suite
```

**Project Layout**

```text
markio/
├── markio/         # FastAPI app, parsers, routers, auth, tasks, SDK/CLI, settings
├── frontend/       # Vue 3 + Pinia + Tailwind CSS 4 console source
├── docs/           # Bilingual user/operator guides, screenshots, and assets
├── tests/          # Pytest suite and fixtures
├── compose.yaml    # Same-origin API + console + internal Redis compose stack
├── data/           # Runtime task state and async uploads
├── logs/           # Runtime logs
└── outputs/        # Saved parse outputs
```

</details>

---

<div align="center">
  <sub>MIT License &copy; <a href="https://github.com/Tendo33">Simon Sun (Tendo33)</a> &nbsp;·&nbsp; <a href="LICENSE">LICENSE</a></sub>
</div>

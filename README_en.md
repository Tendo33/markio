<div align="center">

<img src="docs/assets/hero.webp" alt="markio" width="100%" />

<br />

<h3>基于 FastAPI、Docling 与 MinerU 4 的 API 优先文档解析平台——将 PDF、办公文档、网页与生物数据转为结构化 Markdown。</h3>

<p>
  <a href="markio/__init__.py"><img src="https://img.shields.io/badge/version-v0.2.0--alpha-10B981?style=flat&labelColor=0D1117" alt="Version v0.2.0-alpha" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11%2B-1F2937?style=flat&labelColor=0D1117&logo=python&logoColor=E5E7EB" alt="Python 3.11+" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/stack-FastAPI%20%C2%B7%20Vue%203-1F2937?style=flat&labelColor=0D1117&logo=fastapi&logoColor=E5E7EB" alt="FastAPI and Vue 3" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1F2937?style=flat&labelColor=0D1117" alt="MIT License" /></a>
</p>

<p>
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp;
  <a href="#核心亮点">核心亮点</a> &nbsp;·&nbsp;
  <a href="#控制台预览">控制台</a> &nbsp;·&nbsp;
  <a href="#系统架构">系统架构</a> &nbsp;·&nbsp;
  <a href="#详细参考">详细参考</a>
</p>

<sub><a href="README.md">English</a> &nbsp;/&nbsp; <strong>简体中文</strong></sub>

<br />

<img src="docs/assets/showcase.webp" alt="Markio 控制台展示" width="100%" />

</div>

> [!NOTE]
> **Alpha 状态（`v0.2.0`）：** Markio 当前适用于内部环境、staging 验证与接口集成开发，尚不定位为完全加固的 GA 平台。主 Web 界面为托管在 `/console` 的 Vue 3 控制台（另提供可选 Gradio 预览），任务队列默认使用内存后端，Redis 为可选组件。

## 核心亮点

- **多格式解析与自动分发** — 集成 Docling、MinerU 4、pypandoc 与 BioPython，支持 PDF、DOC/DOCX、PPT/PPTX、XLSX、HTML、EPUB、图片 OCR、URL、FASTA 与 GenBank，并通过 `/v1/parse_file` 自动路由常见文件类型。
- **同步接口与优先级异步队列** — 同时提供 `/v1/parse_*` 同步解析路由与支持优先级的 `/v1/tasks/*` 异步队列。本地默认使用零外部依赖的内存后端，需要持久化与多进程协作时切换至 `TASK_QUEUE_BACKEND=redis`。
- **本地与远程统一的 CLI / SDK** — 内置 `markio` Typer 命令行与异步 `MarkioSDK`。既可在进程内直接调用本地解析器，也可通过 `--api-base-url` 与 Bearer JWT 指向远程 Markio 服务。
- **同源 Vue 3 运维控制台** — 由 FastAPI 在 `/console` 同源托管（基于 Vue 3、Pinia、Tailwind CSS 4 与 Vite 构建至 `markio/webapp`），支持按文件类型动态展示参数、查看状态计数、耗时分布与任务历史。
- **JWT 鉴权与统一 URL 安全** — 所有 `/v1/*` 路由强制校验 `Authorization: Bearer <JWT>`，仪表盘按 owner 隔离，队列控制限定 admin。本地、SDK 与远程 URL 解析共用 SSRF 防护、域名白名单与连接层 IP 绑定。
- **MinerU 4 引擎与可选 MCP** — 支持 MinerU 4 `pipeline`（`basic` 档位）及本地或 OpenAI 兼容远程 VLM 引擎（`standard` 档位），无 GPU 时自动回退至 ONNX + llama.cpp；设置 `ENABLE_MCP=true` 即可挂载 MCP 端点。

## 控制台预览

Vue 3 控制台用于拖拽上传文档、按格式配置 PDF 解析选项，并实时跟踪异步队列状态：

<div align="center">

<img src="docs/screenshots/dashboard.webp" alt="控制台仪表盘：各任务状态计数、平均与 P95 耗时，以及最近任务列表" width="92%" />

<sub><strong>仪表盘</strong> — 各任务状态计数、平均与 P95 耗时，以及按 owner 隔离的最近任务列表。</sub>

<br />
<br />

<img src="docs/screenshots/submit.webp" alt="提交任务页：拖拽上传区、优先级与输出目录，非 PDF 文件会自动隐藏 PDF 专属参数" width="92%" />

<sub><strong>提交任务</strong> — 拖拽上传区、队列优先级、输出目录，以及非 PDF 文件自动隐藏的专属参数。</sub>

</div>

## 快速开始

需要 Python `3.11.5+`（推荐使用 [`uv`](https://docs.astral.sh/uv/)）以及 Node.js `18+` 与 `pnpm`（用于构建前端控制台）。Docker、LibreOffice（用于 `.doc` / `.ppt`）与 Redis（用于 `TASK_QUEUE_BACKEND=redis`）为可选依赖。

### 1. 本地启动后端

```bash
git clone https://github.com/Tendo33/markio.git
cd markio

uv sync
uv pip install -e .

cp .env.example .env
# 启动前务必在 .env 中设置 AUTH_JWT_SECRET
python markio/main.py
```

> [!IMPORTANT]
> 启动服务前必须在 `.env` 中配置 `AUTH_JWT_SECRET`，所有 `/v1/*` 接口都会校验 HS256 Bearer Token。启动后可访问 API 文档 `http://localhost:8000/docs` 与健康检查 `http://localhost:8000/healthz`。

### 2. 构建 Vue 控制台

当 Vue 构建产物输出到 `markio/webapp` 目录后，后端会将 `/console` 作为 SPA 同源托管：

```bash
pnpm --prefix frontend install
pnpm --prefix frontend run build
```

构建完成后访问 `http://localhost:8000/console`。若缺少构建产物，`/console` 会按设计返回提示型 fallback 页面，而非损坏的空白页。

### 3. Docker Compose（API + 控制台 + 内部 Redis）

```bash
export AUTH_JWT_SECRET="<strong-random-secret>"
export REDIS_PASSWORD="<redis-password>"
docker compose up -d
```

Compose 采用同源部署（8000 端口同时提供 `/v1/*` 与 `/console`），Redis 仅在内部网络暴露。运行镜像基于 `nvidia/cuda:13.0.2-cudnn-runtime-ubuntu24.04`，默认将 MinerU `--tier standard` 模型预置在 `/root/.mineru`（`MINERU_MODEL_SOURCE=local`）；如需跳过模型下载，构建时传入 `--build-arg INSTALL_MODELS=0`。

## 常见用法

### REST API

```bash
# 同步解析本地文件（自动分发格式）
curl -X POST "http://localhost:8000/v1/parse_file" \
  -H "Authorization: Bearer <YOUR_JWT>" \
  -F "file=@./sample.docx"

# 解析网页 URL
curl -X POST "http://localhost:8000/v1/parse_url?url=https://example.com" \
  -H "Authorization: Bearer <YOUR_JWT>"

# 提交异步解析任务
curl -X POST "http://localhost:8000/v1/tasks/submit" \
  -H "Authorization: Bearer <YOUR_JWT>" \
  -F "file=@./sample.pdf" \
  -F "parse_method=auto" \
  -F "lang=ch" \
  -F "priority=5"

# 查询任务列表、个人仪表盘与管理员队列状态
curl -H "Authorization: Bearer <YOUR_JWT>" "http://localhost:8000/v1/tasks?page=1&page_size=20"
curl -H "Authorization: Bearer <YOUR_JWT>" "http://localhost:8000/v1/tasks/dashboard"
curl -H "Authorization: Bearer <ADMIN_JWT>" "http://localhost:8000/v1/tasks/queue"
```

### CLI 与 Python SDK

在环境变量中设置 `MARKIO_API_BASE_URL` 与 `MARKIO_API_TOKEN`，即可让 `markio` CLI 与 `MarkioSDK` 默认以远程模式工作，无需每次重复传参。

```bash
# 本地 CLI 模式（完成可编辑安装后可用）
markio pdf ./sample.pdf --method auto
markio docx ./sample.docx --save
markio url https://example.com

# 远程 CLI 模式（连接已运行的 Markio 服务）
markio --api-base-url http://localhost:8000 --token <YOUR_JWT> pdf ./sample.pdf --save
```

```python
import asyncio
from markio.sdk.markio_sdk import MarkioSDK

async def main():
    # 本地模式（传入 api_base_url 与 token 即切换为远程模式）
    sdk = MarkioSDK(output_dir="outputs")
    result = await sdk.parse_pdf("sample.pdf", parse_method="auto")
    print(result["content"][:500])

asyncio.run(main())
```

## 系统架构

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#111827', 'primaryTextColor': '#F9FAFB', 'primaryBorderColor': '#374151', 'lineColor': '#6B7280', 'secondaryColor': '#1F2937', 'tertiaryColor': '#0D1117', 'fontFamily': 'ui-sans-serif, system-ui, sans-serif'}}}%%
flowchart LR
    A["客户端 (REST / SDK / CLI / Console)"] --> B["FastAPI 应用 + JWT 鉴权"]
    B --> C["同步解析路由 (/v1/parse_*)"]
    B --> D["异步任务路由 (/v1/tasks/*)"]
    B --> E["Vue 控制台挂载 (/console)"]
    C --> F["Parser Registry + 请求守卫"]
    D --> H["任务管理器 (内存或 Redis)"]
    F --> G["Docling / MinerU 4 / URL / 生物解析器"]
    H --> G
    H -.-> I["Redis 任务存储与缓存 (可选)"]

    classDef surface fill:#111827,stroke:#374151,color:#F9FAFB,stroke-width:1.2px
    classDef accent fill:#10B981,stroke:#10B981,color:#FFFFFF,stroke-width:1.2px
    class A,C,D,E,F,H,I surface
    class B,G accent
```

## 详细参考

### 支持的输入格式与接口映射

| 输入类型 | 专用接口 | `/v1/parse_file` 自动分发 |
| --- | --- | --- |
| PDF | `/v1/parse_pdf_file` | 是 |
| DOC / DOCX | `/v1/parse_doc_file`、`/v1/parse_docx_file` | 是 |
| PPT / PPTX | `/v1/parse_ppt_file`、`/v1/parse_pptx_file` | 是 |
| XLSX | `/v1/parse_xlsx_file` | 是 |
| HTML / HTM | `/v1/parse_html_file` | 是 |
| EPUB | `/v1/parse_epub_file` | 是 |
| 图片 OCR | `/v1/parse_image_file` | 是 |
| URL | `/v1/parse_url` | 否 |
| FASTA | `/v1/parse_fasta_file` | 否 |
| GenBank | `/v1/parse_genbank_file` | 否 |

### 双语文档与测试命令

| 主题 | 中文 | English |
| --- | --- | --- |
| CLI 使用指南 | [docs/cli_usage_zh.md](docs/cli_usage_zh.md) | [docs/cli_usage.md](docs/cli_usage.md) |
| Python SDK | [docs/sdk_usage_zh.md](docs/sdk_usage_zh.md) | [docs/sdk_usage.md](docs/sdk_usage.md) |
| Vue 控制台 | [docs/console_frontend_zh.md](docs/console_frontend_zh.md) | [docs/console_frontend.md](docs/console_frontend.md) |
| 生物数据解析 | [docs/biological_data_parsing_zh.md](docs/biological_data_parsing_zh.md) | [docs/biological_data_parsing.md](docs/biological_data_parsing.md) |
| Redis 集成 | — | [docs/REDIS_INTEGRATION.md](docs/REDIS_INTEGRATION.md) |
| 测试指南 | — | [tests/README.md](tests/README.md) |

```bash
uv run pytest                        # 默认测试套件（跳过 live 标记）
uv run pytest -m live                # 需要真实外部服务的测试
uv run ruff check .                  # 后端静态检查
pnpm --prefix frontend run build     # 前端类型检查并构建至 markio/webapp
pnpm --prefix frontend run test:e2e  # 构建并运行 Playwright E2E 测试
```

<details>
<summary><strong>配置项、环境变量与 MinerU 4 运行说明</strong></summary>

核心配置定义于 `markio/settings/config_model.py`，通过 `.env` 加载：

| 变量 | 默认值 | 作用 |
| --- | --- | --- |
| `AUTH_JWT_SECRET` | `""` | 所有 `/v1/*` 路由必需的 HS256 JWT 密钥 |
| `AUTH_JWT_ALGORITHM` | `HS256` | JWT 签名算法 |
| `CORS_ALLOW_ORIGINS` | `""` | 逗号分隔的允许源；为空时仅允许同源 |
| `PDF_PARSE_ENGINE` | `pipeline` | `pipeline`、`vlm-engine`、`hybrid-engine`、`vlm-http-client`、`hybrid-http-client` |
| `MINERU_DEVICE_MODE` | `cuda` | `cuda`、`cpu` 或 `mps` |
| `MINERU_MODEL_SOURCE` | `auto` | `auto`、`huggingface`、`modelscope` 或 `local` |
| `VLM_SERVER_URL` | `None` | 使用 `*-http-client` 引擎时必填的远端 VLM 地址 |
| `VLM_API_KEY` | `None` | 远端 VLM 服务可选 API Key |
| `REDIS_ENABLED` | `false` | 启用 Redis 缓存与队列特性 |
| `TASK_QUEUE_BACKEND` | `memory` | `memory` 或 `redis` |
| `TASK_WORKER_COUNT` | `2` | 异步任务 worker 数量 |
| `TASK_MAX_UPLOAD_SIZE_BYTES` | `52428800` | 异步上传文件大小上限（50 MB） |
| `TASK_PROCESSING_TIMEOUT_SECONDS` | `0` | 仅 Redis 后端：超时仍处于 `processing` 的任务将重新入队 |
| `RATE_LIMIT_ENABLED` | `true` | 轻量级按 IP 与路由限流 |
| `RATE_LIMIT_TRUST_PROXY_HEADERS` | `false` | 处于受控反向代理后时，信任 `Forwarded` / `X-Forwarded-For` |
| `ENABLE_MCP` | `false` | 挂载 MCP 服务端点 |
| `MARKIO_API_BASE_URL` | `""` | CLI / SDK 远程模式默认地址 |
| `MARKIO_API_TOKEN` | `""` | CLI / SDK 远程模式默认 Bearer Token |

URL 安全相关环境变量（`markio/parsers/url_parser.py`）：`URL_FETCH_MODE`（`direct` / `jina_proxy`）、`URL_PROXY_BASE`、`URL_REQUEST_TIMEOUT_SECONDS`（`30`）、`URL_MAX_RESPONSE_BYTES`（`5242880`）、`URL_BLOCK_PRIVATE_NETWORKS`（`true`）、`URL_ALLOWED_DOMAINS`、`URL_MAX_REDIRECTS`（`3`）。Redis 部署细节见 [docs/REDIS_INTEGRATION.md](docs/REDIS_INTEGRATION.md)。

**MinerU 4 与 GPU 运行说明**

- **档位映射：** PDF 解析基于 MinerU 4 `MinerUParser`：`pipeline` 对应 `basic` 档位，`vlm-*` 与 `hybrid-*` 对应 `standard` 档位（本地 VLM 引擎自动选择；`*-http-client` 使用 `VLM_SERVER_URL` 与可选 `VLM_API_KEY`）。MinerU 4 中 `vlm-engine` 与 `hybrid-engine` 映射到同一 `standard` 档位，行为一致（两个 `*-http-client` 同理）。
- **GPU 与无卡回退：** MinerU 4 / vLLM 0.28 拉取 CUDA 13 版 PyTorch，GPU 宿主机需 NVIDIA 驱动 `>= 580`（CUDA 13.0.2 基础镜像建议 `580.95.05+`）。无 GPU 环境会自动回退到 ONNX + llama.cpp（速度较慢但可运行）。
- **非 Docker 预下载模型：** 执行 `mineru-models-download --tier standard -s modelscope`（仅 pipeline 用 `--tier basic`），并按需设置 `MINERU_MODEL_SOURCE` 为 `auto`、`huggingface`、`modelscope` 或 `local`。
- **MinerU 4 变更说明：** 已移除按次指定 OCR 语言（`lang` 参数仅保留兼容并会被忽略）；提取的图片输出至 `<name>_artifacts/`；不再生成 `_layout.pdf` 与 `_spans.pdf` 调试叠加图；`MINERU_MIN_BATCH_INFERENCE_SIZE` 与 `MINERU_VIRTUAL_VRAM_SIZE` 已失效。

</details>

<details>
<summary><strong>安全基线、已知边界与项目结构</strong></summary>

**当前安全基线**

- **API 鉴权：** 所有 `/v1/*` 路由均要求合法 JWT；队列暂停/恢复与全局队列状态接口要求 `role=admin`；`/v1/tasks/dashboard` 严格按 owner 隔离；控制台通过 `localStorage` 持久化前端托管 token，过期或格式错误的 token 会被视为不可用。
- **MCP 行为：** `/v1/mcp/*` 与已废弃的 legacy `/mcp/*` 在校验或解析失败时均返回标准 FastAPI 非 2xx 错误包，legacy `/mcp/*` 保留废弃响应头。
- **URL 获取安全：** 本地解析器、本地 SDK 与远程 `/v1/parse_url` 共享同一实现——仅允许 `http`/`https`，默认拦截私网/回环/链路本地/多播/保留与未指定地址，限制超时、响应体大小与跳转次数，重定向前再次校验目标，并在直连模式将解析后的 IP 绑定到真实连接层。

**已知边界**

- 项目当前为 `alpha`（`v0.2.0`），尚未达到 GA 标准。
- 控制台鉴权目前仍采用前端 token 模式。
- FASTA 与 GenBank 尚无专属 CLI 子命令或 `MarkioSDK` 封装，请直接调用 `/v1/parse_fasta_file`、`/v1/parse_genbank_file` 或对应 parser 模块。
- `/console` 的 fallback 页面是刻意保留的降级提示，用于指出 `markio/webapp` 缺少前端构建产物。

**项目结构**

```text
markio/
├── markio/         # FastAPI 应用、解析器、路由、鉴权、任务队列、SDK/CLI 与配置
├── frontend/       # Vue 3 + Pinia + Tailwind CSS 4 控制台源码
├── docs/           # 中英双语文档、控制台截图与视觉素材
├── tests/          # Pytest 测试套件与测试样例
├── compose.yaml    # 同源 API + 控制台 + 内部 Redis 编排文件
├── data/           # 运行时任务状态与异步上传文件
├── logs/           # 运行日志
└── outputs/        # 保存的解析结果
```

</details>

---

<div align="center">
  <sub>MIT License &copy; <a href="https://github.com/Tendo33">Simon Sun (Tendo33)</a> &nbsp;·&nbsp; <a href="LICENSE">LICENSE</a></sub>
</div>

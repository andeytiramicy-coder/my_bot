# Telegram AI Assistant & Channel Monitor (`my_bot`)

![Python](https://img.shields.io/badge/my_bot-active-2EA043)
![aiogram 3](https://img.shields.io/badge/my_bot-active-2EA043)
![SQLite](https://img.shields.io/badge/my_bot-active-2EA043)
![LLM Backend](https://img.shields.io/badge/my_bot-active-2EA043)

> **Asynchronous Telegram AI Assistant and Automated Channel Monitoring Service built on Python and `aiogram 3`.** Combines multi-turn conversational AI backed by local **Ollama** or **OpenAI-compatible** LLM endpoints, persistent per-chat SQLite context memory, keyword/semantic channel post filtering, and scheduled digest delivery.

---

## Key Features

- **Dual-Provider Async LLM Engine:** Connects seamlessly to local **Ollama** instances (`/api/chat`) or any **OpenAI-compatible** REST endpoint (`/v1/chat/completions`) with streaming/chunked responses, configurable system prompts, and temperature controls.
- **Persistent SQLite Conversation Memory:** Stores multi-turn dialogue history, user preferences, and active system personas in an async SQLite database (`aiosqlite` / `WAL` mode) with sliding-window context pruning.
- **Real-Time Channel & Feed Monitoring:** Tracks subscribed Telegram channels and public feeds asynchronously, evaluating incoming posts against regex/keyword watchlists and AI relevance classifiers before forwarding alerts.
- **Role-Based Access & Rate-Limit Middlewares:** Protects bot commands and LLM inference endpoints via whitelist/admin ID guards, anti-flood throttling middlewares, and graceful error recovery.
- **Rich Markdown & Long-Message Formatting:** Automatically splits oversized LLM responses along safe paragraph/code-block boundaries and sanitizes Telegram MarkdownV2 / HTML entities to prevent API parse errors.
- **Background Scheduler & Digests:** Runs non-blocking periodic tasks alongside the `aiogram 3` Dispatcher to aggregate monitored channel highlights and deliver scheduled summaries.

---

## Architecture

| Subsystem / Layer | Core Responsibility | Technical Stack & Implementation |
| :--- | :--- | :--- |
| **Bot Entrypoint & Dispatcher** | Initializes `Bot` and `Dispatcher`, registers routers/middlewares, and manages startup/shutdown hooks. | Python `asyncio`, `aiogram 3.x` |
| **Middleware Pipeline** | Enforces user authorization whitelists, per-user rate limits, and structured request/latency logging. | `aiogram.BaseMiddleware`, Token Bucket |
| **Command & Chat Routers** | Handles `/start`, `/help`, `/clear`, `/model`, `/watch`, and free-form conversational message routing. | `aiogram.Router`, FSM States |
| **LLM Inference Client** | Formats chat history payloads, invokes Ollama or OpenAI-compatible APIs, and handles timeouts/retries. | `aiohttp` / `httpx.AsyncClient` |
| **Channel Monitor Worker** | Polls/listens to target channels, deduplicates seen post IDs, filters by keywords/LLM score, and notifies subscribers. | Async Background Task, Deduplication Set |
| **SQLite Storage Repository** | Persists chat histories, monitored channel subscriptions, filter rules, and user settings asynchronously. | `aiosqlite`, SQLite `WAL` Mode |
| **Message Formatter & Splitter** | Converts Markdown output into Telegram-safe HTML/Markdown chunks respecting 4096-char limits. | Regex Sanitizer, Safe Chunker |

---

## Configuration (`.env`)

Copy `.env.example` to `.env` and fill in your Telegram credentials and optional AI settings:

```ini
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_ID=123456789
ALLOWED_IDS=123456789,987654321

WORKSPACE_DIR=/workspace
DEFAULT_PROJECT=ai_helper

AI_API_KEY=
AI_BASE_URL=https://openrouter.ai
AI_MODEL=deepseek/deepseek-chat:free
```

---

## Quick Start (Docker Server Deployment)

Run the bot inside an isolated Docker container with `./projects` mounted to `/workspace`:

```bash
cp .env.example .env && mkdir -p projects data && docker compose up -d --build
```

### Local Launch (Without Docker)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Core Bot Commands

| Command | Access | Description |
| :--- | :--- | :--- |
| `/menu` / `/panel` | Whitelisted (`ALLOWED_IDS`) | Opens the mobile inline control panel (`Git Status`, `Git Pull`, `Pytest`, `Logs`, `Archive`, `Switch Project`). |
| `/sh <cmd>` | Whitelisted (`ALLOWED_IDS`) | Executes a shell command safely inside `WORKSPACE_DIR` with a 30s timeout. |
| `/start` | Authorized | Initializes user profile and displays quick actions. |

---

## Project Structure

```text
my_bot/
├── .backups/
│   ├── config.py.143711.bak
│   ├── database.py.143729.bak
│   ├── handlers.py.143815.bak
│   ├── main.py.143832.bak
│   └── README.md.205540.bak
├── .env
├── .env.example
├── .gitignore
├── .watcher_req_mtime
├── ai_engine.py
├── config.py
├── database.py
├── handlers.py
├── knowledge.txt
├── main.py
├── PROJECT_CONTEXT.txt
├── README.md
├── README.ru.md
├── requirements.txt
├── run.log
├── study_code.txt
├── tasks.txt
└── tg_scraper.py
```

---

## Operational Notes

- **Switching Between Ollama & OpenAI-Compatible APIs:** Set `LLM_PROVIDER=openai` and point `LLM_BASE_URL` to any compatible gateway (e.g., OpenRouter, vLLM, LM Studio, or DeepSeek) without modifying handler code.
- **SQLite Concurrency:** Keep `PRAGMA journal_mode=WAL;` enabled so concurrent background channel-monitor writes never block interactive user chat reads.

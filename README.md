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

Create a `.env` file in `C:\Projects\my_bot\.env` with your Telegram credentials, LLM provider settings, and database paths:

```ini
# Telegram Bot Credentials
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
ADMIN_IDS=123456789,987654321
ALLOWED_USER_IDS=123456789

# LLM Provider Configuration (ollama | openai)
LLM_PROVIDER=ollama
LLM_BASE_URL=http://localhost:11434
LLM_API_KEY=ollama
LLM_MODEL=qwen2.5:14b
LLM_TIMEOUT_SECONDS=120
MAX_CONTEXT_MESSAGES=20

# Storage & Channel Monitor Settings
DB_PATH=data/my_bot.db
MONITOR_INTERVAL_SECONDS=300
DEFAULT_KEYWORDS=release,update,alert
```

---

## Quick Start

### 1. Environment & Dependencies

```bash
cd C:\Projects\my_bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Local LLM (Optional — Ollama)

```bash
ollama serve
ollama pull qwen2.5:14b
```

### 3. Launch the Bot

```bash
python bot.py
```

### 4. Core Bot Commands

| Command | Access | Description |
| :--- | :--- | :--- |
| `/start` | Authorized | Initializes user profile, displays active LLM backend, and shows quick actions. |
| `/clear` | Authorized | Wipes current conversation history in SQLite to start a fresh context window. |
| `/model [name]` | Admin / User | Switches active LLM model or displays current temperature and context limits. |
| `/watch [channel]` | Admin | Subscribes the monitor worker to a target channel with optional keyword filters. |
| `/status` | Admin | Reports uptime, SQLite database size, active watchlists, and LLM endpoint health. |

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

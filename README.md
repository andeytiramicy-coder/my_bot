# My Bot — Asynchronous Telegram AI Assistant

![Stack](https://shields.ioaiogram-3.x-26A5E4?logo=telegram&logoColor=white) ![Type](https://shields.ioStorage-SQLite-003B57) ![Build](https://shields.iobuild-passing-brightgreen)

Asynchronous Telegram AI assistant built with Python and aiogram 3 featuring persistent SQLite memory and background channel monitoring.

## Key Features

- **Persistent Dialogue Memory** — per-user multi-turn conversation context stored in SQLite.
- **Background Channel Watcher** — monitors target Telegram channels and delivers keyword-filtered digests.
- **Pluggable LLM Adapter** — supports local Ollama models and OpenAI-compatible cloud APIs.

## System Architecture

| Module | Responsibility |
| :--- | :--- |
| `main.py` | Bot dispatcher, routers, and polling lifecycle |
| `memory.py` | Per-user SQLite conversational context store |
| `watcher.py` | Background channel monitor and keyword filter |
| `llm_client.py` | Unified adapter for local and cloud LLMs |

## Quick Start

```bash
git clone https://github.commy_bot.git
cd my_bot
python main.py
```

# 🤖 Telegram AI Assistant & Channel Monitor Bot (`my_bot`)

![Python](https://shields.io)
![Aiogram](https://shields.io)
![SQLite](https://shields.io)
![OpenAI API](https://shields.io)

Асинхронный Telegram-бот на **Python (`aiogram 3`)** со встроенным ИИ-ассистентом на базе OpenAI-совместимых LLM, сохранением истории диалогов в **SQLite** и фоновым мониторингом Telegram-каналов.

---

### ✨ Ключевые возможности

* **🧠 ИИ-консультант с контекстом диалога (`ai_engine.py` + `database.py`):**
  * Поддержка OpenAI-совместимых API (OpenRouter / Ollama / локальные модели) и базы знаний.
  * Хранение последних сообщений пользователя в SQLite для связных и точных ответов.
* **📡 Фоновый мониторинг Telegram-каналов (`tg_scraper.py` + `main.py`):**
  * Одновременный запуск бота и фонового парсера публикаций с фильтрацией по ключевым словам и пересылкой целевых постов.
* **⚡ Чистая модульная архитектура (`handlers.py` + `config.py`):**
  * Разделение маршрутизации команд, работы с БД, конфигурации через `.env` и логики ИИ.

---

### ⚡ Быстрый старт

1. **Клонируйте репозиторий и создайте виртуальное окружение:**
   git clone https://github.com
   cd my_bot
   python -m venv .venv
   .venv\Scripts\activate

2. **Установите зависимости и настройте `.env`:**
   pip install aiogram aiosqlite httpx python-dotenv
   cp .env.example .env

3. **Запустите бота:**
   python main.py

---

### 👤 Автор

* **Разработчик:** Иван ([https://github.com](https://github.com))
* **Telegram для связи:** [@aoriastra](https://t.me)

## 📂 Архитектура проекта

```text
my_bot/
├── ai_engine.py
├── config.py
├── database.py
├── handlers.py
├── knowledge.txt
├── main.py
├── README.md
├── requirements.txt
└── tg_scraper.py
```

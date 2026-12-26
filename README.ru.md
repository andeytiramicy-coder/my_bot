# Telegram AI-ассистент и мобильный пульт (`my_bot`)

> 🌍 [English version](README.md) | 🇷🇺 **Русская версия**

Асинхронный Telegram-бот на базе Python и `aiogram 3` для управления проектами с телефона (`Git Status`, `Git Pull`, `Pytest`, `Логи`, `Архив`, `Смена проекта`), безопасного выполнения консольных команд в изолированной рабочей папке и фонового мониторинга каналов.

---

## Быстрый запуск в Docker на сервере (одной командой)

Бот запускается внутри изолированного контейнера от непривилегированного пользователя `botuser` с монтированием локальной папки `./projects` в `/workspace`:

```bash
cp .env.example .env && mkdir -p projects data && docker compose up -d --build
```

*(Перед запуском укажите ваш `BOT_TOKEN` и `ALLOWED_IDS` в файле `.env`).*

---

## Настройка (`.env`)

Скопируйте `.env.example` в `.env` и заполните параметры:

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

## Локальный запуск (без Docker)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## Основные команды бота

| Команда | Доступ | Описание |
| :--- | :--- | :--- |
| `/menu` / `/panel` | Белый список (`ALLOWED_IDS`) | Открывает мобильный пульт с inline-кнопками управления проектами. |
| `/sh <команда>` | Белый список (`ALLOWED_IDS`) | Безопасно выполняет консольную команду внутри `WORKSPACE_DIR` с таймаутом 30 сек. |
| `/start` | Авторизованные | Инициализация профиля и главное меню бота. |
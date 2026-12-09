import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"


def _load_env() -> None:
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text("utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


_load_env()

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "0") or 0)
PROXY_URL = os.environ.get("PROXY_URL", "").strip()
CHECK_INTERVAL = int(os.environ.get("CHECK_INTERVAL", "300") or 300)
DB_PATH = BASE_DIR / "jobs_tg.db"

DEFAULT_CHANNELS = [
    "python_job_offers",
    "freelance_python",
    "it_freelance_ru",
    "zadachi_freelance",
    "birzha_frilans",
    "freelance_taverna",
    "work_freelance_tg",
    "parsing_zakaz",
]

KEYWORDS = [
    "python",
    "питон",
    "бот",
    "bot",
    "aiogram",
    "telebot",
    "telegram",
    "телеграм",
    "парс",
    "скрап",
    "playwright",
    "selenium",
    "fastapi",
    "flask",
    "django",
    "api",
    "скрипт",
    "автоматизац",
    "нейросет",
    "gpt",
    "llm",
    "ии",
    "бэкенд",
    "backend",
]

STOP_WORDS = [
    "ищу работу",
    "резюме",
    "предоставлю услуги",
    "выполню на заказ",
    "сделаю бот",
    "ищу заказ",
    "казино",
    "арбитраж",
    "крипт",
    "сигнал",
    "ставка",
    "менеджер по продажам",
    "колл-центр",
    "оператор пк",
    "водитель",
    "курьер",
]

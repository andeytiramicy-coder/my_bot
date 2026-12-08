from openai import AsyncOpenAI
import config


def load_knowledge() -> str:
    if config.KNOWLEDGE_FILE.exists():
        return config.KNOWLEDGE_FILE.read_text(encoding="utf-8")
    return "Прайс-лист временно обновляется. Оставьте номер телефона, и мастер перезвонит."


def fallback_reply(user_text: str, knowledge: str) -> str:
    words = [w.lower() for w in user_text.split() if len(w) > 3]
    matched = [line for line in knowledge.splitlines() if any(w in line.lower() for w in words)]
    if matched:
        info = "\n".join(matched[:6])
        return f"По вашему запросу в прайсе есть:\n{info}\n\nНапишите марку авто и номер телефона для записи!"
    return f"Наш актуальный прайс:\n\n{knowledge[:900]}\n\nНапишите марку авто и телефон, чтобы записаться."


async def generate_reply(user_text: str, history: list[dict]) -> str:
    knowledge = load_knowledge()
    if not config.AI_API_KEY:
        return fallback_reply(user_text, knowledge)

    system_prompt = (
        "Ты вежливый ИИ-менеджер автосервиса. Отвечай строго по базе знаний ниже, "
        "не выдумывай цены. Если клиент хочет записаться, попроси марку авто и номер телефона.\n\n"
        f"{knowledge}"
    )
    messages = [{"role": "system", "content": system_prompt}, *history, {"role": "user", "content": user_text}]

    try:
        client = AsyncOpenAI(api_key=config.AI_API_KEY, base_url=config.AI_BASE_URL)
        resp = await client.chat.completions.create(
            model=config.AI_MODEL,
            messages=messages,
            temperature=0.3,
            max_tokens=450,
        )
        return (resp.choices[0].message.content or "").strip() or fallback_reply(user_text, knowledge)
    except Exception:
        return fallback_reply(user_text, knowledge)

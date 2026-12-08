import re
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
import config, database, ai_engine

router = Router()
PHONE_RE = re.compile(r"(?:\+7|8|7)[\s\-\(\)]*\d{3}[\s\-\(\)]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    name = message.from_user.first_name or "Клиент"
    await message.answer(
        f"Здравствуйте, {name}! Я ИИ-помощник автосервиса.\n"
        "Подскажу цены на услуги и помогу записаться — просто напишите, что вас интересует."
    )


@router.message(Command("update"))
async def cmd_update(message: Message) -> None:
    if config.ADMIN_ID and message.from_user.id != config.ADMIN_ID:
        await message.answer("Эта команда доступна только администратору.")
        return
    new_text = (message.text or "").replace("/update", "", 1).strip()
    if len(new_text) < 10:
        await message.answer("Отправьте команду вместе с новым текстом прайса:\n/update Новый прайс-лист...")
        return
    config.KNOWLEDGE_FILE.write_text(new_text, encoding="utf-8")
    await message.answer("✅ Прайс-лист успешно обновлен! Бот уже отвечает по новым ценам.")


@router.message(F.text)
async def handle_client_message(message: Message) -> None:
    user_id = message.from_user.id
    user_name = message.from_user.full_name or "Без имени"
    text = message.text.strip()

    phone_match = PHONE_RE.search(text)
    if phone_match:
        phone = phone_match.group(0)
        lead_id = database.add_lead(user_id, user_name, phone, text)
        if config.ADMIN_ID:
            admin_msg = (
                f"🔥 НОВАЯ ЗАЯВКА #{lead_id}\n"
                f"👤 Клиент: {user_name} (ID: {user_id})\n"
                f"📞 Телефон: {phone}\n"
                f"💬 Сообщение: {text}"
            )
            try:
                await message.bot.send_message(config.ADMIN_ID, admin_msg)
            except Exception:
                pass
        database.add_message(user_id, "user", text)
        reply = f"Спасибо, {user_name}! Ваша заявка #{lead_id} принята, мастер свяжется с вами по номеру {phone}."
        database.add_message(user_id, "assistant", reply)
        await message.answer(reply)
        return

    await message.bot.send_chat_action(message.chat.id, "typing")
    history = database.get_history(user_id, limit=10)
    reply = await ai_engine.generate_reply(text, history)
    database.add_message(user_id, "user", text)
    database.add_message(user_id, "assistant", reply)
    await message.answer(reply)

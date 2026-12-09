import html
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from config import ADMIN_CHAT_ID
from database import (
    add_channel,
    get_channels,
    get_setting,
    remove_channel,
    set_setting,
)
from tg_scraper import scan_all_channels

router = Router()


def get_main_kb() -> ReplyKeyboardMarkup:
    paused = get_setting("paused", "0") == "1"
    toggle_label = "▶️ Старт автопоиска" if paused else "⏸ Пауза автопоиска"
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Проверить сейчас")],
            [
                KeyboardButton(text="📋 Каналы"),
                KeyboardButton(text=toggle_label),
            ],
        ],
        resize_keyboard=True,
    )


def get_target_chat_id() -> int:
    if ADMIN_CHAT_ID:
        return ADMIN_CHAT_ID
    saved = get_setting("owner_chat_id", "0")
    return int(saved) if saved.isdigit() else 0


def format_job_card(job: dict) -> tuple[str, InlineKeyboardMarkup]:
    title = html.escape(job["title"])
    text = html.escape(job["text"])
    channel = html.escape(job["channel"])
    budget = html.escape(job["budget"])
    contact = html.escape(job["contact"] or "в тексте поста")

    msg = (
        f"🔥 <b>Новый заказ в @{channel}</b>\n"
        f"💰 <b>Бюджет:</b> {budget}\n"
        f"👤 <b>Контакт:</b> {contact}\n\n"
        f"<b>{title}</b>\n\n"
        f"{text}"
    )
    buttons = [
        [
            InlineKeyboardButton(
                text="✉️ Написать заказчику",
                url=job["contact_url"],
            )
        ]
    ]
    if job["post_url"] != job["contact_url"]:
        buttons.append(
            [
                InlineKeyboardButton(
                    text="🔗 Открыть пост в канале",
                    url=job["post_url"],
                )
            ]
        )
    return msg, InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    set_setting("owner_chat_id", str(message.chat.id))
    await message.answer(
        "👋 <b>Монитор фриланс-заказов в Telegram запущен!</b>\n\n"
        f"Твой Chat ID: <code>{message.chat.id}</code>\n"
        "Бот проверяет открытые Telegram-каналы каждые 5 минут и присылает подходящие заказы.\n\n"
        "Команды управления каналами:\n"
        "• <code>/add имя_канала</code> — добавить канал\n"
        "• <code>/del имя_канала</code> — удалить канал",
        parse_mode="HTML",
        reply_markup=get_main_kb(),
    )


@router.message(F.text == "🔍 Проверить сейчас")
async def btn_check_now(message: Message) -> None:
    set_setting("owner_chat_id", str(message.chat.id))
    wait_msg = await message.answer("⏳ Сканирую Telegram-каналы...")
    jobs = await scan_all_channels()
    if not jobs:
        await wait_msg.edit_text("✅ Новых подходящих заказов пока нет.")
        return

    await wait_msg.edit_text(f"🎯 Найдено новых заказов: {len(jobs)}")
    for job in jobs[:15]:
        card_text, kb = format_job_card(job)
        await message.answer(
            card_text,
            parse_mode="HTML",
            reply_markup=kb,
            disable_web_page_preview=True,
        )


@router.message(F.text == "📋 Каналы")
async def btn_channels(message: Message) -> None:
    channels = get_channels()
    if not channels:
        await message.answer(
            "Список каналов пуст. Добавь канал командой:\n<code>/add имя_канала</code>",
            parse_mode="HTML",
        )
        return
    lines = "\n".join(f"• @{ch}" for ch in channels)
    await message.answer(
        f"📋 <b>Отслеживаемые каналы ({len(channels)}):</b>\n\n{lines}\n\n"
        "Добавить: <code>/add канал</code>\nУдалить: <code>/del канал</code>",
        parse_mode="HTML",
    )


@router.message(F.text.in_({"⏸ Пауза автопоиска", "▶️ Старт автопоиска"}))
async def btn_toggle_pause(message: Message) -> None:
    paused = get_setting("paused", "0") == "1"
    new_state = "0" if paused else "1"
    set_setting("paused", new_state)
    status_txt = (
        "⏸ Фоновый автопоиск поставлен на паузу."
        if new_state == "1"
        else "▶️ Фоновый автопоиск снова активен!"
    )
    await message.answer(status_txt, reply_markup=get_main_kb())


@router.message(Command("add"))
async def cmd_add_channel(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "Укажи username или ссылку канала, например:\n<code>/add freelance_python</code>",
            parse_mode="HTML",
        )
        return
    ok, clean = add_channel(parts[1])
    if not clean:
        await message.answer("⚠️ Некорректное имя канала.")
    elif ok:
        await message.answer(f"✅ Канал @{clean} добавлен в мониторинг.")
    else:
        await message.answer(f"ℹ️ Канал @{clean} уже есть в списке.")


@router.message(Command("del"))
async def cmd_del_channel(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "Укажи username канала для удаления, например:\n<code>/del freelance_python</code>",
            parse_mode="HTML",
        )
        return
    ok, clean = remove_channel(parts[1])
    if ok:
        await message.answer(f"🗑️ Канал @{clean} удалён из списка.")
    else:
        await message.answer(f"⚠️ Канал @{clean} не найден в списке.")

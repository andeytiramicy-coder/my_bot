import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from config import BOT_TOKEN, CHECK_INTERVAL, PROXY_URL
from database import get_setting, init_db
from handlers import format_job_card, get_target_chat_id, router
from mobile_panel import router as mobile_panel_router
from shell_executor import router as shell_executor_router
from tg_scraper import scan_all_channels


async def background_monitor(bot: Bot) -> None:
    await asyncio.sleep(5)
    while True:
        try:
            if get_setting("paused", "0") != "1":
                chat_id = get_target_chat_id()
                if chat_id:
                    jobs = await scan_all_channels()
                    for job in jobs[:15]:
                        card_text, kb = format_job_card(job)
                        await bot.send_message(
                            chat_id=chat_id,
                            text=card_text,
                            parse_mode="HTML",
                            reply_markup=kb,
                            disable_web_page_preview=True,
                        )
                        await asyncio.sleep(0.6)
        except Exception as e:
            print(f"[Фоновый мониторинг Ошибка]: {e}")
        await asyncio.sleep(CHECK_INTERVAL)


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "Укажи BOT_TOKEN в файле C:\\Projects\\my_bot\\.env перед запуском!"
        )

    init_db()
    session = AiohttpSession(proxy=PROXY_URL) if PROXY_URL else None
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()
    dp.include_router(shell_executor_router)
    dp.include_router(mobile_panel_router)
    dp.include_router(router)

    monitor_task = asyncio.create_task(background_monitor(bot))
    print(
        f"🤖 Монитор Telegram-каналов запущен (интервал {CHECK_INTERVAL} сек., "
        f"прокси: {'ВКЛ' if PROXY_URL else 'ВЫКЛ'})"
    )
    try:
        await dp.start_polling(bot)
    finally:
        monitor_task.cancel()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

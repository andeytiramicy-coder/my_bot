import asyncio
import html
import uvicorn
from aiogram import Bot, Dispatcher
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import config, database, handlers

app = FastAPI(title="AI Bot Admin")


@app.get("/", response_class=HTMLResponse)
async def dashboard() -> str:
    leads = database.get_leads(50)
    rows = "".join(
        f"<tr><td>{l['id']}</td><td>{html.escape(l['created_at'])}</td>"
        f"<td>{html.escape(l['name'])}</td><td>{html.escape(l['phone'])}</td>"
        f"<td>{html.escape(l['request_text'])}</td></tr>"
        for l in leads
    )
    return (
        f"<html><body style='font-family:sans-serif;padding:20px'>"
        f"<h2>Заявки клиентов ({len(leads)})</h2>"
        f"<table border='1' cellpadding='8' cellspacing='0'>"
        f"<tr><th>ID</th><th>Дата</th><th>Клиент</th><th>Телефон</th><th>Запрос</th></tr>"
        f"{rows or '<tr><td colspan=5>Заявок пока нет</td></tr>'}</table></body></html>"
    )


async def run_web() -> None:
    cfg = uvicorn.Config(app, host=config.WEB_HOST, port=config.WEB_PORT, log_level="warning")
    server = uvicorn.Server(cfg)
    await server.serve()


async def run_bot() -> None:
    if not config.BOT_TOKEN:
        raise RuntimeError("Укажите BOT_TOKEN в файле .env")
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(handlers.router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


async def main() -> None:
    database.init_db()
    print(f"Веб-панель запущена: http://{config.WEB_HOST}:{config.WEB_PORT}")
    await asyncio.gather(run_web(), run_bot())


if __name__ == "__main__":
    asyncio.run(main())

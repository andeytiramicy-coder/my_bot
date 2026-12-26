import html
import os
from pathlib import Path

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from shell_executor import get_allowed_ids, get_workspace_dir, run_console_command

router = Router(name="mobile_panel")

DEFAULT_PROJECT = os.getenv("DEFAULT_PROJECT", "ai_helper")


def _list_projects() -> list[str]:
    workspace = get_workspace_dir()
    if not workspace.exists() or not workspace.is_dir():
        return [DEFAULT_PROJECT]
    projects = sorted(
        entry.name
        for entry in workspace.iterdir()
        if entry.is_dir() and not entry.name.startswith(".") and not entry.name.startswith("_")
    )
    return projects or [DEFAULT_PROJECT]


def _resolve_project_dir(project_name: str) -> Path | None:
    safe_name = Path(project_name).name
    if not safe_name or safe_name != project_name:
        return None
    workspace = get_workspace_dir()
    candidate = (workspace / safe_name).resolve()
    if workspace in candidate.parents and candidate.is_dir():
        return candidate
    return None


def build_main_keyboard(project: str = DEFAULT_PROJECT) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Git Status", callback_data=f"mp:act:gs:{project}"),
                InlineKeyboardButton(text="⬇️ Git Pull", callback_data=f"mp:act:gp:{project}"),
            ],
            [
                InlineKeyboardButton(text="🧪 Pytest", callback_data=f"mp:act:test:{project}"),
                InlineKeyboardButton(text="📜 Логи", callback_data=f"mp:act:logs:{project}"),
            ],
            [
                InlineKeyboardButton(text="📦 Архив", callback_data=f"mp:act:zip:{project}"),
                InlineKeyboardButton(text="📁 Смена проекта", callback_data=f"mp:projects:{project}"),
            ],
        ]
    )


def _is_allowed(user) -> bool:
    return user is not None and user.id in get_allowed_ids()


@router.message(Command("menu", "panel"), F.from_user.func(_is_allowed))
async def cmd_mobile_panel(message: Message) -> None:
    projects = _list_projects()
    active = DEFAULT_PROJECT if DEFAULT_PROJECT in projects else projects[0]
    await message.answer(
        f"🎛 <b>Мобильный пульт управления</b>\n"
        f"Активный проект: <code>{html.escape(active)}</code>\n"
        f"Выбери действие кнопкой или отправь <code>/sh &lt;команда&gt;</code>:",
        reply_markup=build_main_keyboard(active),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("mp:projects:"), F.from_user.func(_is_allowed))
async def cb_choose_project(call: CallbackQuery) -> None:
    current = call.data.split(":", 2)[2]
    projects = _list_projects()[:12]
    rows = [
        [InlineKeyboardButton(text=f"📂 {proj}", callback_data=f"mp:set:{proj}")]
        for proj in projects
    ]
    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data=f"mp:set:{current}")])
    if call.message:
        try:
            await call.message.edit_text(
                "📁 <b>Выбери проект в рабочей папке:</b>",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
                parse_mode="HTML",
            )
        except TelegramBadRequest:
            pass
    await call.answer()


@router.callback_query(F.data.startswith("mp:set:"), F.from_user.func(_is_allowed))
async def cb_set_project(call: CallbackQuery) -> None:
    proj = call.data.split(":", 2)[2]
    if _resolve_project_dir(proj) is None:
        await call.answer("⚠️ Проект не найден", show_alert=True)
        return
    if call.message:
        try:
            await call.message.edit_text(
                f"🎛 <b>Мобильный пульт управления</b>\n"
                f"Активный проект: <code>{html.escape(proj)}</code>",
                reply_markup=build_main_keyboard(proj),
                parse_mode="HTML",
            )
        except TelegramBadRequest:
            pass
    await call.answer(f"Выбран проект: {proj}")


@router.callback_query(F.data.startswith("mp:act:"), F.from_user.func(_is_allowed))
async def cb_run_project_action(call: CallbackQuery) -> None:
    _, _, action, proj = call.data.split(":", 3)
    proj_dir = _resolve_project_dir(proj)
    if proj_dir is None:
        await call.answer("⚠️ Директория проекта недоступна", show_alert=True)
        return

    action_titles = {
        "gs": "Git Status",
        "gp": "Git Pull",
        "test": "Pytest",
        "logs": "Логи (run.log)",
        "zip": "Сборка архива",
    }

    if os.name == "nt":
        logs_cmd = 'powershell -NoProfile -Command "if (Test-Path run.log) { Get-Content run.log -Tail 30 } else { \'Файл run.log не найден\' }"'
        pytest_cmd = r'if exist "..\.venv\Scripts\python.exe" (..\.venv\Scripts\python.exe -m pytest -v) else (python -m pytest -v)'
        zip_cmd = (
            f'python -c "import shutil, tempfile, pathlib; '
            f'out = pathlib.Path(tempfile.gettempdir()) / \'{proj}_build\'; '
            f'p = shutil.make_archive(str(out), \'zip\', \'.\'); print(\'Архив сохранён:\', p)"'
        )
    else:
        logs_cmd = 'if [ -f run.log ]; then tail -n 30 run.log; else echo "Файл run.log не найден"; fi'
        pytest_cmd = 'if [ -x ../.venv/bin/python ]; then ../.venv/bin/python -m pytest -v; else pytest -v; fi'
        zip_cmd = (
            f'python3 -c "import shutil, tempfile, pathlib; '
            f'out = pathlib.Path(tempfile.gettempdir()) / \'{proj}_build\'; '
            f'p = shutil.make_archive(str(out), \'zip\', \'.\'); print(\'Архив сохранён:\', p)"'
        )

    commands = {
        "gs": "git status -s && git log -n 3 --oneline",
        "gp": "git pull",
        "test": pytest_cmd,
        "logs": logs_cmd,
        "zip": zip_cmd,
    }

    cmd = commands.get(action)
    if not cmd:
        await call.answer("⚠️ Неизвестное действие", show_alert=True)
        return

    await call.answer(f"⏳ {action_titles.get(action, action)}...")
    result = await run_console_command(cmd, cwd=proj_dir, timeout=45)
    title = action_titles.get(action, action)
    if call.message:
        try:
            await call.message.edit_text(
                f"🎛 <b>{html.escape(proj)}</b> → <b>{html.escape(title)}</b>\n"
                f"<pre>{html.escape(result)}</pre>",
                reply_markup=build_main_keyboard(proj),
                parse_mode="HTML",
            )
        except TelegramBadRequest:
            pass
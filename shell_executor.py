import asyncio
import html
import os
from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router(name="shell_executor")


def get_allowed_ids() -> set[int]:
    raw = os.getenv("ALLOWED_IDS", "")
    return {int(item.strip()) for item in raw.split(",") if item.strip().isdigit()}


def get_workspace_dir() -> Path:
    default_ws = r"C:\Projects" if os.name == "nt" else "/workspace"
    raw = os.getenv("WORKSPACE_DIR", default_ws).strip() or default_ws
    return Path(raw).resolve()


FORBIDDEN_PATTERNS: tuple[str, ...] = (
    "rm -rf /",
    "rm -rf /*",
    "mkfs",
    "dd if=",
    ":(){ :|:& };:",
    "format ",
    "del /f /s /q c:\\",
    "rd /s /q c:\\",
    "shutdown",
    "reboot",
)


def _is_safe_cwd(target_dir: Path, workspace_root: Path) -> bool:
    try:
        resolved_target = target_dir.resolve()
        return resolved_target == workspace_root or workspace_root in resolved_target.parents
    except OSError:
        return False


def _has_parent_traversal(cmd: str) -> bool:
    tokens = cmd.replace("\\", "/").split()
    for tok in tokens:
        cleaned = tok.strip("\"'`;|&()")
        if cleaned == ".." or cleaned.startswith("../") or "/../" in cleaned or cleaned.endswith("/.."):
            return True
    return False


async def run_console_command(
    cmd: str,
    cwd: str | Path | None = None,
    timeout: int = 30,
) -> str:
    clean_cmd = (cmd or "").strip()
    if not clean_cmd:
        return "⚠️ Пустая команда."

    low_cmd = clean_cmd.lower()
    if any(pattern in low_cmd for pattern in FORBIDDEN_PATTERNS):
        return "⛔ Команда заблокирована фильтром безопасности."

    if _has_parent_traversal(clean_cmd):
        return "⛔ Выход за пределы WORKSPACE_DIR ('..') запрещён."

    workspace_root = get_workspace_dir()
    workspace_root.mkdir(parents=True, exist_ok=True)

    target_dir = Path(cwd).resolve() if cwd is not None else workspace_root
    if not _is_safe_cwd(target_dir, workspace_root):
        return f"⛔ Рабочая папка {target_dir} выходит за пределы {workspace_root}."

    if not target_dir.exists() or not target_dir.is_dir():
        return f"⚠️ Директория не найдена: {target_dir}"

    try:
        proc = await asyncio.create_subprocess_shell(
            clean_cmd,
            cwd=str(target_dir),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    except Exception as exc:
        return f"❌ Ошибка запуска процесса: {exc}"

    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        output = stdout.decode("utf-8", errors="replace").strip()
        if not output:
            output = f"(Команда выполнена без вывода, код возврата: {proc.returncode})"
    except asyncio.TimeoutError:
        try:
            proc.kill()
            await proc.communicate()
        except Exception:
            pass
        output = f"⏱ Превышен таймаут ({timeout} сек) — процесс принудительно остановлен."

    if len(output) > 3600:
        output = "...[обрезано]...\n" + output[-3600:]
    return output


@router.message(Command("sh"), F.from_user.func(lambda u: u is not None and u.id in get_allowed_ids()))
async def cmd_shell(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        ws = html.escape(str(get_workspace_dir()))
        await message.answer(
            f"Использование: <code>/sh &lt;команда&gt;</code>\n"
            f"Рабочая директория: <code>{ws}</code>",
            parse_mode="HTML",
        )
        return

    cmd = parts[1].strip()
    wait_msg = await message.answer(
        f"⏳ Выполняю: <code>{html.escape(cmd)}</code>...",
        parse_mode="HTML",
    )
    result = await run_console_command(cmd)
    await wait_msg.edit_text(
        f"💻 <b>Результат:</b>\n<pre>{html.escape(result)}</pre>",
        parse_mode="HTML",
    )
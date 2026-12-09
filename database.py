import sqlite3
from config import DB_PATH, DEFAULT_CHANNELS


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS channels (
                username TEXT PRIMARY KEY,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS seen_posts (
                post_uid TEXT PRIMARY KEY,
                channel TEXT,
                title TEXT,
                contact TEXT,
                post_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )
        cnt = conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0]
        if cnt == 0:
            for ch in DEFAULT_CHANNELS:
                conn.execute(
                    "INSERT OR IGNORE INTO channels(username) VALUES (?)",
                    (ch.lower().lstrip("@"),),
                )


def get_channels() -> list[str]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT username FROM channels ORDER BY username ASC"
        ).fetchall()
    return [r["username"] for r in rows]


def add_channel(raw_name: str) -> tuple[bool, str]:
    clean = (
        raw_name.strip()
        .replace("https://t.me", "")
        .replace("https://t.me", "")
        .replace("http://t.me", "")
        .strip("/")
        .lstrip("@")
        .lower()
    )
    if not clean or "/" in clean or len(clean) < 3:
        return False, ""
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO channels(username) VALUES (?)",
            (clean,),
        )
        return cur.rowcount > 0, clean


def remove_channel(raw_name: str) -> tuple[bool, str]:
    clean = raw_name.strip().lstrip("@").lower()
    with get_conn() as conn:
        cur = conn.execute(
            "DELETE FROM channels WHERE username = ?",
            (clean,),
        )
        return cur.rowcount > 0, clean


def is_post_seen(post_uid: str) -> bool:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT 1 FROM seen_posts WHERE post_uid = ?",
            (post_uid,),
        ).fetchone()
    return row is not None


def save_post(
    post_uid: str,
    channel: str,
    title: str,
    contact: str,
    post_url: str,
) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO seen_posts(post_uid, channel, title, contact, post_url)
            VALUES (?, ?, ?, ?, ?)
            """,
            (post_uid, channel, title, contact, post_url),
        )
        return cur.rowcount > 0


def get_setting(key: str, default: str = "") -> str:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT value FROM settings WHERE key = ?",
            (key,),
        ).fetchone()
    return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings(key, value) VALUES (?, ?)",
            (key, value),
        )

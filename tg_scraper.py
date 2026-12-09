import asyncio
import re
from bs4 import BeautifulSoup
from config import KEYWORDS, PROXY_URL, STOP_WORDS
from database import get_channels, is_post_seen, save_post
import httpx

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
}


def is_relevant_post(text: str) -> bool:
    low = text.lower()
    if any(sw in low for sw in STOP_WORDS):
        return False
    return any(kw in low for kw in KEYWORDS)


def extract_contact(text: str, channel: str) -> str:
    ignore = {
        channel.lower(),
        "bot",
        "admin",
        "support",
        "manager",
        "chat",
        "channel",
        "job",
        "freelance",
    }
    for m in re.finditer(r"@([a-zA-Z][a-zA-Z0-9_]{3,31})", text):
        uname = m.group(1)
        low = uname.lower()
        if low not in ignore and not low.endswith("bot"):
            return f"@{uname}"
    return ""


def extract_budget(text: str) -> str:
    m = re.search(
        r"(?:бюджет|оплата|зп|цена|ставка|до|от)?\s*(\d[\d\s]{1,9}\s*(?:₽|руб\.?|р\.|usd|\$|€|usdt|k|к))",
        text,
        re.IGNORECASE,
    )
    if m:
        return m.group(1).strip()
    return "По договорённости"


def _make_client() -> httpx.AsyncClient:
    kwargs = {
        "headers": HEADERS,
        "timeout": httpx.Timeout(20.0),
        "follow_redirects": True,
    }
    if PROXY_URL:
        kwargs["proxy"] = PROXY_URL
    return httpx.AsyncClient(**kwargs)


async def fetch_channel_jobs(
    client: httpx.AsyncClient, channel: str, limit_posts: int = 15
) -> list[dict]:
    url = f"https://t.me{channel}"
    found: list[dict] = []
    try:
        resp = await client.get(url)
        if resp.status_code != 200:
            print(f"[TG | @{channel}] HTTP {resp.status_code}")
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        widgets = soup.select(".tgme_widget_message")
        for msg in widgets[-limit_posts:]:
            post_id = (msg.get("data-post") or "").strip()
            if not post_id:
                continue

            post_uid = f"tg_{post_id.replace('/', '_')}"
            if is_post_seen(post_uid):
                continue

            text_el = msg.select_one(".tgme_widget_message_text")
            if not text_el:
                continue

            for br in text_el.find_all("br"):
                br.replace_with("\n")
            raw_text = text_el.get_text(" ", strip=True)
            raw_text = re.sub(r"[ \t]+", " ", raw_text).strip()
            if len(raw_text) < 25:
                continue

            if not is_relevant_post(raw_text):
                save_post(post_uid, channel, "skip", "", f"https://t.me{post_id}")
                continue

            lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
            title = (lines[0] if lines else raw_text)[:100]
            contact = extract_contact(raw_text, channel)
            budget = extract_budget(raw_text)
            post_url = f"https://t.me{post_id}"
            contact_url = (
                f"https://t.me{contact.lstrip('@')}" if contact else post_url
            )

            if save_post(post_uid, channel, title, contact, post_url):
                found.append(
                    {
                        "uid": post_uid,
                        "channel": channel,
                        "title": title,
                        "text": raw_text[:950],
                        "budget": budget,
                        "contact": contact,
                        "contact_url": contact_url,
                        "post_url": post_url,
                    }
                )
    except Exception as e:
        print(f"[TG Ошибка | @{channel}]: {e}")
    return found


async def scan_all_channels() -> list[dict]:
    channels = get_channels()
    if not channels:
        return []
    new_jobs: list[dict] = []
    async with _make_client() as client:
        tasks = [fetch_channel_jobs(client, ch) for ch in channels]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for res in results:
            if isinstance(res, list):
                new_jobs.extend(res)
    return new_jobs

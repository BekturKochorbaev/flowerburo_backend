import asyncio
import logging

import httpx

from app.config import IG_SEND_URL, FB_PAGE_ACCESS_TOKEN
from app.core.clients import ig_client

logger = logging.getLogger("flowerburo")


async def ig_send(recipient_id: str, message: dict, _retry: int = 0) -> bool:
    MAX_RETRIES = 3
    RETRY_DELAYS = [0.5, 1.0, 2.0]

    payload = {
        "recipient": {"id": recipient_id},
        "message": message,
    }

    try:
        res = await ig_client.post(
            IG_SEND_URL,
            params={"access_token": FB_PAGE_ACCESS_TOKEN},
            json=payload,
        )
    except httpx.RequestError as e:
        logger.error(f"❌ IG сетевая ошибка [{recipient_id}]: {e}")
        if _retry < MAX_RETRIES:
            await asyncio.sleep(RETRY_DELAYS[_retry])
            return await ig_send(recipient_id, message, _retry + 1)
        return False

    if res.status_code == 200:
        logger.info(f"✅ Sent to {recipient_id}")
        return True

    if res.status_code == 429:
        retry_after = int(res.headers.get("Retry-After", 5))
        logger.warning(f"⏳ IG rate limit [{recipient_id}], ждём {retry_after}с")
        await asyncio.sleep(retry_after)
        if _retry < MAX_RETRIES:
            return await ig_send(recipient_id, message, _retry + 1)
        return False

    if res.status_code in (500, 502, 503, 504):
        logger.warning(f"⚠️ IG {res.status_code} [{recipient_id}], попытка {_retry + 1}")
        if _retry < MAX_RETRIES:
            await asyncio.sleep(RETRY_DELAYS[_retry])
            return await ig_send(recipient_id, message, _retry + 1)
        return False

    logger.error(f"❌ IG {res.status_code} [{recipient_id}]: {res.text}")
    return False


async def send_typing(recipient_id: str):
    try:
        await ig_client.post(
            IG_SEND_URL,
            params={"access_token": FB_PAGE_ACCESS_TOKEN},
            json={"recipient": {"id": recipient_id}, "sender_action": "typing_on"},
        )
    except Exception:
        pass


async def send_plain_text(sender_id: str, text: str):
    text = text.strip()
    if not text:
        return
    for chunk in _split_text(text, 1000):
        await ig_send(sender_id, {"text": chunk})
        await asyncio.sleep(0.3)


async def send_quick_replies(sender_id: str, text: str, buttons: list[str]):
    quick_replies = [
        {"content_type": "text", "title": btn[:20], "payload": btn}
        for btn in buttons[:13]
    ]
    await ig_send(sender_id, {"text": text, "quick_replies": quick_replies})


async def send_product_cards(sender_id: str, message: str, products: list[dict]):
    if not products:
        await send_plain_text(sender_id, message)
        return

    await send_typing(sender_id)
    await asyncio.sleep(0.5)
    await ig_send(sender_id, {"text": message})
    await asyncio.sleep(0.5)

    for i, p in enumerate(products):
        photo = p.get("photo_url", "")
        if photo:
            await ig_send(sender_id, {
                "attachment": {"type": "image", "payload": {"url": photo}}
            })
            await asyncio.sleep(1.0)

        desc = f"Код: {p.get('code')} | {p.get('name')}\nЦена: {p.get('price')} сом"
        await ig_send(sender_id, {"text": desc})
        if i < len(products) - 1:
            await asyncio.sleep(0.5)

    await asyncio.sleep(1.5)

    quick_replies = [
        {"content_type": "text", "title": f"#{p.get('code')} {p.get('name')}"[:20], "payload": str(p.get("code"))}
        for p in products[:13]
    ]
    await ig_send(sender_id, {"text": "Нажмите кнопку, чтобы выбрать букет ⬇️", "quick_replies": quick_replies})


async def send_url_button(sender_id: str, message: str, url: str, title: str = "Оплатить заказ"):
    payload = {
        "attachment": {
            "type": "template",
            "payload": {
                "template_type": "button",
                "text": message,
                "buttons": [{"type": "web_url", "url": url, "title": title[:20]}],
            },
        }
    }
    await ig_send(sender_id, payload)


def _split_text(text: str, max_len: int = 1000) -> list[str]:
    if len(text) <= max_len:
        return [text]
    chunks = []
    while text:
        if len(text) <= max_len:
            chunks.append(text)
            break
        cut = text.rfind("\n", 0, max_len)
        if cut == -1:
            cut = text.rfind(" ", 0, max_len)
        if cut == -1:
            cut = max_len
        chunks.append(text[:cut])
        text = text[cut:].lstrip()
    return chunks

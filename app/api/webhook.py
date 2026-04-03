import json
import hmac
import hashlib
import logging

from fastapi import APIRouter, Request, Response, BackgroundTasks

from app.config import FB_APP_SECRET, IG_ACCOUNT_ID, VERIFY_TOKEN
from app.core.state import is_duplicate, is_rate_limited, cleanup_caches
from app.services.processor import process_and_reply

logger = logging.getLogger("flowerburo")
router = APIRouter()


def _verify_signature(body: bytes, signature_header: str | None) -> bool:
    if not FB_APP_SECRET:
        return True
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = hmac.new(FB_APP_SECRET.encode(), body, hashlib.sha256).hexdigest()
    received = signature_header.removeprefix("sha256=")
    return hmac.compare_digest(expected, received)


@router.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == VERIFY_TOKEN:
        logger.info("✅ Webhook verified")
        return Response(content=params.get("hub.challenge"))
    return Response(content="Verification failed", status_code=403)


@router.post("/webhook")
async def handle_webhook(request: Request, background_tasks: BackgroundTasks):
    body = await request.body()

    signature = request.headers.get("X-Hub-Signature-256")
    if not _verify_signature(body, signature):
        logger.error("❌ Неверная подпись webhook")
        return Response(content="Invalid signature", status_code=403)

    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return Response(content="Invalid JSON", status_code=400)

    logger.info("📨 Webhook received")

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event["sender"]["id"]

            if sender_id == IG_ACCOUNT_ID:
                continue

            message = event.get("message", {})
            if not message:
                continue

            msg_id = message.get("mid", "")
            if is_duplicate(msg_id):
                continue
            cleanup_caches()

            user_text = None
            if "quick_reply" in message:
                user_text = message["quick_reply"]["payload"]
            elif "text" in message:
                user_text = message["text"]

            if user_text and not is_rate_limited(sender_id):
                background_tasks.add_task(process_and_reply, sender_id, user_text)

    return Response(content="EVENT_RECEIVED", status_code=200)

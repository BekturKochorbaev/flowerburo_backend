import time
import logging

from fastapi import APIRouter

from app.models.schemas import WebChatRequest
from app.core.state import user_conversations
from app.services.dify import call_dify

logger = logging.getLogger("flowerburo")
router = APIRouter()


@router.post("/api/chat")
async def web_chat(payload: WebChatRequest):
    if not payload.message.strip():
        return {"answer": "Напишите сообщение 🌸"}

    answer, conv_id = await call_dify(payload.user_id, payload.message)

    if conv_id:
        user_conversations[payload.user_id] = (conv_id, time.time())

    return {"answer": answer}

import json
import time
import asyncio
import logging

import httpx

from app.config import DIFY_API_KEY, DIFY_BASE_URL, SESSION_TTL
from app.core.clients import dify_client
from app.core.state import user_conversations

logger = logging.getLogger("flowerburo")


async def call_dify(sender_id: str, text: str) -> tuple[str, str]:
    url = f"{DIFY_BASE_URL}/chat-messages"
    headers = {
        "Authorization": f"Bearer {DIFY_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": {},
        "query": text,
        "response_mode": "streaming",
        "user": sender_id,
    }

    # ─── Получаем conversation_id с проверкой TTL ───
    session = user_conversations.get(sender_id)
    conv_id = ""
    if session:
        saved_conv_id, last_active = session
        if time.time() - last_active < SESSION_TTL:
            conv_id = saved_conv_id
        else:
            logger.info(f"🕐 Сессия истекла для {sender_id}")
            user_conversations.pop(sender_id, None)

    if conv_id:
        payload["conversation_id"] = conv_id

    # ─── Retry логика ───
    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            answer_parts = []
            new_conv_id = conv_id

            async with dify_client.stream("POST", url, headers=headers, json=payload) as response:
                if response.status_code != 200:
                    error_body = await response.aread()
                    logger.error(f"Dify error {response.status_code}: {error_body.decode()}")
                    if attempt < max_retries:
                        await asyncio.sleep(2)
                        continue
                    return ("Извините, техническая заминка 🌸", "")

                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue

                    chunk = line[6:].strip()
                    if not chunk:
                        continue

                    try:
                        event = json.loads(chunk)
                    except json.JSONDecodeError:
                        continue

                    event_type = event.get("event")

                    if event_type == "message":
                        text_chunk = event.get("answer", "")
                        if text_chunk:
                            answer_parts.append(text_chunk)

                    elif event_type == "message_end":
                        new_conv_id = event.get("conversation_id", conv_id)
                        logger.info(f"✅ Dify stream завершён, conv_id={new_conv_id}")

                    elif event_type == "workflow_finished":
                        if not new_conv_id:
                            new_conv_id = event.get("conversation_id", conv_id)

                    elif event_type == "error":
                        logger.error(f"Dify stream error: {event.get('message')}")
                        return ("Извините, техническая заминка 🌸", "")

            full_answer = "".join(answer_parts).strip()
            logger.info(f"🤖 Собран ответ ({len(answer_parts)} чанков): {full_answer[:200]}")

            if full_answer:
                return (full_answer, new_conv_id)
            else:
                logger.warning("⚠️ Dify вернул пустой streaming ответ")
                if attempt < max_retries:
                    await asyncio.sleep(2)
                    continue
                return ("Извините, техническая заминка 🌸", "")

        except httpx.ReadTimeout:
            logger.warning(f"⏳ Dify timeout (попытка {attempt + 1}/{max_retries + 1})")
            if attempt < max_retries:
                await asyncio.sleep(2)
                continue
            return ("Извините, бот загружается. Попробуйте через несколько секунд 🌸", "")

        except Exception as e:
            logger.error(f"❌ Dify ошибка: {e}")
            return ("Извините, техническая заминка 🌸", "")

    return ("Извините, техническая заминка 🌸", "")

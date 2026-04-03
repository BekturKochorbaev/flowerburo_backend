import time
import logging
import traceback

from app.core.state import user_conversations
from app.services.dify import call_dify
from app.services.parser import parse_bot_response
from app.services import instagram as ig

logger = logging.getLogger("flowerburo")


async def process_and_reply(sender_id: str, text: str):
    try:
        await ig.send_typing(sender_id)

        bot_answer, conv_id = await call_dify(sender_id, text)

        if conv_id:
            user_conversations[sender_id] = (conv_id, time.time())

        logger.info(f"🤖 Ответ для {sender_id}: {bot_answer[:200]}")

        # ─── Пустой ответ → сброс сессии и повтор ───
        if not bot_answer or not bot_answer.strip() or bot_answer.strip() in ("", "."):
            logger.warning(f"⚠️ Пустой ответ, сброс сессии {sender_id}")
            user_conversations.pop(sender_id, None)
            bot_answer, conv_id = await call_dify(sender_id, text)
            if conv_id:
                user_conversations[sender_id] = (conv_id, time.time())

        if not bot_answer or not bot_answer.strip():
            bot_answer = "Здравствуйте 🌸 Помогу подобрать букет! Напишите «Привет» чтобы начать."

        # ─── Парсинг и отправка ───
        parsed = parse_bot_response(bot_answer)

        if parsed:
            if "products" in parsed:
                await ig.send_product_cards(
                    sender_id, parsed["message"], parsed["products"]
                )
            elif "url_button" in parsed:
                btn = parsed["url_button"]
                await ig.send_url_button(
                    sender_id, parsed["message"], btn["url"], btn.get("title", "Оплатить заказ")
                )
            elif "buttons" in parsed:
                await ig.send_quick_replies(
                    sender_id, parsed["message"], parsed["buttons"]
                )
            else:
                await ig.send_plain_text(sender_id, parsed.get("message", ""))
        else:
            await ig.send_plain_text(sender_id, bot_answer)

    except Exception as e:
        logger.error(f"❌ Ошибка process_and_reply [{sender_id}]: {e}\n{traceback.format_exc()}")
        try:
            await ig.send_plain_text(sender_id, "Произошла ошибка, попробуйте ещё раз 🌸")
        except Exception:
            pass

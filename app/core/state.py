import time
from app.config import DEDUP_TTL, RATE_LIMIT_MAX, RATE_LIMIT_WINDOW

# ─── Сессии ───
# { sender_id: (conversation_id, last_active_timestamp) }
user_conversations: dict[str, tuple[str, float]] = {}

# ─── Дедупликация ───
# { message_id: timestamp }
processed_messages: dict[str, float] = {}

# ─── Rate Limiting ───
# { sender_id: [timestamp1, timestamp2, ...] }
rate_limit_store: dict[str, list[float]] = {}


def is_rate_limited(sender_id: str) -> bool:
    now = time.time()
    window_start = now - RATE_LIMIT_WINDOW

    timestamps = rate_limit_store.get(sender_id, [])
    timestamps = [t for t in timestamps if t > window_start]

    if len(timestamps) >= RATE_LIMIT_MAX:
        return True

    timestamps.append(now)
    rate_limit_store[sender_id] = timestamps
    return False


def is_duplicate(msg_id: str) -> bool:
    if not msg_id:
        return False
    if msg_id in processed_messages:
        return True
    processed_messages[msg_id] = time.time()
    return False


def cleanup_caches():
    now = time.time()

    expired = [k for k, v in processed_messages.items() if now - v > DEDUP_TTL]
    for k in expired:
        del processed_messages[k]

    inactive = [
        sid for sid, ts in rate_limit_store.items()
        if not ts or now - max(ts) > RATE_LIMIT_WINDOW * 2
    ]
    for sid in inactive:
        del rate_limit_store[sid]

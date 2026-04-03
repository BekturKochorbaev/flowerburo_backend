from fastapi import APIRouter

from app.config import DIFY_BASE_URL, FB_PAGE_ACCESS_TOKEN
from app.core.clients import dify_client, ig_client
from app.core.state import user_conversations, rate_limit_store, processed_messages

router = APIRouter()


@router.get("/health")
async def health():
    checks = {}

    try:
        res = await dify_client.get(f"{DIFY_BASE_URL.rstrip('/v1')}/health", timeout=5.0)
        checks["dify"] = "ok" if res.status_code == 200 else f"degraded ({res.status_code})"
    except Exception as e:
        checks["dify"] = f"unavailable ({str(e)[:50]})"

    try:
        res = await ig_client.get(
            "https://graph.facebook.com/v21.0/me",
            params={"access_token": FB_PAGE_ACCESS_TOKEN},
            timeout=5.0,
        )
        checks["instagram"] = "ok" if res.status_code == 200 else f"degraded ({res.status_code})"
    except Exception as e:
        checks["instagram"] = f"unavailable ({str(e)[:50]})"

    overall = "ok" if all(v == "ok" for v in checks.values()) else "degraded"

    return {
        "status": overall,
        "checks": checks,
        "active_conversations": len(user_conversations),
        "rate_limit_store_size": len(rate_limit_store),
        "dedup_cache_size": len(processed_messages),
    }

import os
from dotenv import load_dotenv

load_dotenv()

# ─── Instagram / Facebook ───
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
FB_PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN", "")
IG_ACCOUNT_ID = os.getenv("IG_ACCOUNT_ID", "")
FB_APP_SECRET = os.getenv("FB_APP_SECRET", "")
IG_SEND_URL = "https://graph.facebook.com/v21.0/me/messages"

# ─── Dify ───
DIFY_API_KEY = os.getenv("DIFY_API_KEY", "")
DIFY_BASE_URL = os.getenv("DIFY_BASE_URL", "http://localhost/v1")

# ─── Sessions & Rate Limiting ───
SESSION_TTL = 60 * 60 * 24       # 24 часа
DEDUP_TTL = 300                   # 5 минут
RATE_LIMIT_MAX = 20               # макс сообщений
RATE_LIMIT_WINDOW = 60            # за N секунд

# ─── Logging ───
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

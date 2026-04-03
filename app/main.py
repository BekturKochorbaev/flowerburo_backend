import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import LOG_LEVEL
from app.core.clients import init_clients, close_clients
from app.api import webhook, chat, payment, health

# ─── Logging ───
logging.basicConfig(level=getattr(logging, LOG_LEVEL, logging.INFO), format="%(asctime)s | %(levelname)s | %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("flowerburo")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_clients()
    logger.info("🚀 HTTP-клиенты запущены")
    yield
    await close_clients()
    logger.info("🛑 HTTP-клиенты закрыты")


app = FastAPI(title="FlowerBuro AI Bot", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routes ───
app.include_router(webhook.router)
app.include_router(chat.router)
app.include_router(payment.router)
app.include_router(health.router)

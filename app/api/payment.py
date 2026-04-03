import asyncio
import logging
import traceback

from fastapi import APIRouter, HTTPException

from app.models.schemas import CreatePaymentRequest
from app.services.finik import FinikClient

logger = logging.getLogger("flowerburo")
router = APIRouter()

finik = FinikClient()


@router.post("/create-payment")
async def create_payment(payload: CreatePaymentRequest):
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: finik.create_payment(amount=payload.amount, name_en=payload.name_en),
        )
        return result
    except Exception as e:
        logger.error(f"❌ Ошибка платежа: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=400, detail=str(e))

from pydantic import BaseModel, Field


class CreatePaymentRequest(BaseModel):
    amount: int = Field(..., json_schema_extra={"example": 100})
    name_en: str = Field(..., json_schema_extra={"example": "Test Payment"})


class WebChatRequest(BaseModel):
    message: str
    user_id: str = "web_anonymous"

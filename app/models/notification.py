from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class NotificationStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"


class NotificationCreate(BaseModel):
    recipient: str = Field(
        min_length=1,
        description="Telegram Chat ID получателя"
    )
    message: str = Field(
        min_length=1,
        description="Текст уведомления"
    )


class NotificationResponse(BaseModel):
    id: str
    recipient: str
    message: str
    status: NotificationStatus
    created_at: datetime
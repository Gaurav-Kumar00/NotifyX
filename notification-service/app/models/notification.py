from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class NotificationStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class NotificationCreate(BaseModel):
    content: str = Field(min_length=5, max_length=240)
    category: str = Field(min_length=1)
    recipient_id: UUID


class NotificationOut(BaseModel):
    id: str
    recipient_id: UUID
    content: str
    category: str
    status: NotificationStatus
    created_at: datetime
    updated_at: datetime

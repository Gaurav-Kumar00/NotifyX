from datetime import datetime
from typing import Any, Optional

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.models.notification import NotificationOut, NotificationStatus

COLLECTION_NAME = "notifications"


class NotificationRepository:
    def __init__(self, database: AsyncIOMotorDatabase):
        self._collection = database[COLLECTION_NAME]

    async def create(self, document: dict[str, Any]) -> NotificationOut:
        await self._collection.insert_one(document)
        return self._to_model(document)

    async def find_by_id(self, notification_id: str) -> Optional[NotificationOut]:
        document = await self._collection.find_one({"_id": notification_id})
        return self._to_model(document) if document else None

    async def find_by_recipient_id(self, recipient_id: str) -> list[NotificationOut]:
        cursor = self._collection.find({"recipient_id": recipient_id}).sort("created_at", -1)
        return [self._to_model(document) async for document in cursor]

    async def count_by_recipient_id(self, recipient_id: str) -> int:
        return await self._collection.count_documents({"recipient_id": recipient_id})

    async def update_status(
        self, notification_id: str, status: NotificationStatus, updated_at: datetime
    ) -> Optional[NotificationOut]:
        document = await self._collection.find_one_and_update(
            {"_id": notification_id},
            {"$set": {"status": status.value, "updated_at": updated_at}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_model(document) if document else None

    @staticmethod
    def _to_model(document: dict[str, Any]) -> NotificationOut:
        return NotificationOut(
            id=document["_id"],
            recipient_id=document["recipient_id"],
            content=document["content"],
            category=document["category"],
            status=document["status"],
            created_at=document["created_at"],
            updated_at=document["updated_at"],
        )

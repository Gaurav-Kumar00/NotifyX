from datetime import datetime, timezone
from uuid import uuid4

from app.messaging.events import EventPublisher
from app.models.notification import NotificationCreate, NotificationOut, NotificationStatus
from app.repositories.notification_repository import NotificationRepository

FAILURE_TEST_CATEGORY = "test-failure"


class NotificationNotFoundError(Exception):
    pass


class NotificationNotFailedError(Exception):
    pass


class NotificationService:
    def __init__(self, repository: NotificationRepository, publisher: EventPublisher, process_topic: str):
        self._repository = repository
        self._publisher = publisher
        self._process_topic = process_topic

    async def create_notification(self, data: NotificationCreate) -> NotificationOut:
        now = datetime.now(timezone.utc)
        document = {
            "_id": str(uuid4()),
            "recipient_id": str(data.recipient_id),
            "content": data.content,
            "category": data.category,
            "status": NotificationStatus.PENDING.value,
            "created_at": now,
            "updated_at": now,
        }
        notification = await self._repository.create(document)
        await self._publisher.publish(self._process_topic, {"notification_id": notification.id})
        return notification

    async def process_notification(self, notification_id: str) -> NotificationOut:
        notification = await self._get_or_raise(notification_id)

        status = (
            NotificationStatus.FAILED
            if notification.category.lower() == FAILURE_TEST_CATEGORY
            else NotificationStatus.SENT
        )
        updated = await self._repository.update_status(notification_id, status, datetime.now(timezone.utc))
        if updated is None:
            raise NotificationNotFoundError(notification_id)
        return updated

    async def retry_notification(self, notification_id: str) -> NotificationOut:
        notification = await self._get_or_raise(notification_id)
        if notification.status != NotificationStatus.FAILED:
            raise NotificationNotFailedError(notification_id)

        updated = await self._repository.update_status(
            notification_id, NotificationStatus.PENDING, datetime.now(timezone.utc)
        )
        await self._publisher.publish(self._process_topic, {"notification_id": notification_id})
        return updated

    async def get_by_id(self, notification_id: str) -> NotificationOut:
        return await self._get_or_raise(notification_id)

    async def get_by_recipient(self, recipient_id: str) -> list[NotificationOut]:
        return await self._repository.find_by_recipient_id(recipient_id)

    async def count_by_recipient(self, recipient_id: str) -> int:
        return await self._repository.count_by_recipient_id(recipient_id)

    async def _get_or_raise(self, notification_id: str) -> NotificationOut:
        notification = await self._repository.find_by_id(notification_id)
        if notification is None:
            raise NotificationNotFoundError(notification_id)
        return notification

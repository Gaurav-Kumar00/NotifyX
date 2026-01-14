import pytest

from app.models.notification import NotificationCreate, NotificationStatus
from app.services.notification_service import NotificationNotFailedError, NotificationNotFoundError

RECIPIENT_ID = "28cd390a-3c99-4ad5-9614-73e959da8db6"


def _create_body(category: str = "social") -> NotificationCreate:
    return NotificationCreate(content="You have a new invite", category=category, recipient_id=RECIPIENT_ID)


async def test_create_notification_starts_pending_and_publishes_process_event(service, publisher):
    notification = await service.create_notification(_create_body())

    assert notification.status == NotificationStatus.PENDING
    assert publisher.published == [("notifications.created", {"notification_id": notification.id})]


async def test_process_notification_marks_sent(service):
    notification = await service.create_notification(_create_body())

    processed = await service.process_notification(notification.id)

    assert processed.status == NotificationStatus.SENT


async def test_process_notification_marks_failed_for_test_failure_category(service):
    notification = await service.create_notification(_create_body(category="test-failure"))

    processed = await service.process_notification(notification.id)

    assert processed.status == NotificationStatus.FAILED


async def test_retry_resets_failed_notification_to_pending_and_republishes(service, publisher):
    notification = await service.create_notification(_create_body(category="test-failure"))
    await service.process_notification(notification.id)
    publisher.published.clear()

    retried = await service.retry_notification(notification.id)

    assert retried.status == NotificationStatus.PENDING
    assert publisher.published == [("notifications.created", {"notification_id": notification.id})]


async def test_retry_raises_for_non_failed_notification(service):
    notification = await service.create_notification(_create_body())
    await service.process_notification(notification.id)

    with pytest.raises(NotificationNotFailedError):
        await service.retry_notification(notification.id)


async def test_process_notification_raises_for_unknown_id(service):
    with pytest.raises(NotificationNotFoundError):
        await service.process_notification("unknown-id")


async def test_get_by_recipient_and_count(service):
    await service.create_notification(_create_body())
    await service.create_notification(_create_body(category="finance"))

    notifications = await service.get_by_recipient(RECIPIENT_ID)
    count = await service.count_by_recipient(RECIPIENT_ID)

    assert len(notifications) == 2
    assert count == 2

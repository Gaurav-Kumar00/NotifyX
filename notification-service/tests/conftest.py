from typing import Any

import pytest
from mongomock_motor import AsyncMongoMockClient

from app.repositories.notification_repository import NotificationRepository
from app.services.notification_service import NotificationService

PROCESS_TOPIC = "notifications.created"


class FakeEventPublisher:
    def __init__(self) -> None:
        self.published: list[tuple[str, dict[str, Any]]] = []

    async def publish(self, topic: str, message: dict[str, Any]) -> None:
        self.published.append((topic, message))


@pytest.fixture
def database():
    client = AsyncMongoMockClient()
    return client["notifyx-test"]


@pytest.fixture
def publisher():
    return FakeEventPublisher()


@pytest.fixture
def service(database, publisher):
    repository = NotificationRepository(database)
    return NotificationService(repository, publisher, PROCESS_TOPIC)

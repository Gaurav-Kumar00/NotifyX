from httpx import ASGITransport, AsyncClient

from app.api.deps import get_notification_service
from app.main import app

RECIPIENT_ID = "28cd390a-3c99-4ad5-9614-73e959da8db6"


def _client(service) -> AsyncClient:
    app.dependency_overrides[get_notification_service] = lambda: service
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def test_create_and_retrieve_notification(service):
    async with _client(service) as client:
        response = await client.post(
            "/notifications",
            json={"content": "You received a pix!", "category": "finance", "recipient_id": RECIPIENT_ID},
        )
        assert response.status_code == 201
        notification = response.json()["notification"]
        assert notification["status"] == "pending"

        detail = await client.get(f"/notifications/id/{notification['id']}")
        assert detail.status_code == 200
        assert detail.json()["notification"]["id"] == notification["id"]

        listed = await client.get(f"/notifications/{RECIPIENT_ID}")
        assert len(listed.json()["notifications"]) == 1

        counted = await client.get(f"/notifications/{RECIPIENT_ID}/count")
        assert counted.json()["count"] == 1
    app.dependency_overrides.clear()


async def test_get_unknown_notification_returns_404(service):
    async with _client(service) as client:
        response = await client.get("/notifications/id/does-not-exist")
        assert response.status_code == 404
    app.dependency_overrides.clear()


async def test_retry_only_allowed_for_failed_notifications(service):
    async with _client(service) as client:
        created = await client.post(
            "/notifications",
            json={"content": "You received a pix!", "category": "test-failure", "recipient_id": RECIPIENT_ID},
        )
        notification_id = created.json()["notification"]["id"]

        conflict = await client.patch(f"/notifications/id/{notification_id}/retry")
        assert conflict.status_code == 409

        await service.process_notification(notification_id)

        retried = await client.patch(f"/notifications/id/{notification_id}/retry")
        assert retried.status_code == 200
        assert retried.json()["notification"]["status"] == "pending"
    app.dependency_overrides.clear()

import pytest
from pydantic import ValidationError

from app.models.notification import NotificationCreate

RECIPIENT_ID = "28cd390a-3c99-4ad5-9614-73e959da8db6"


def test_valid_content_is_accepted():
    notification = NotificationCreate(
        content="New invite waiting for you!",
        category="social",
        recipient_id=RECIPIENT_ID,
    )

    assert notification.content == "New invite waiting for you!"


def test_content_shorter_than_five_characters_is_rejected():
    with pytest.raises(ValidationError):
        NotificationCreate(content="hi", category="social", recipient_id=RECIPIENT_ID)


def test_content_longer_than_240_characters_is_rejected():
    with pytest.raises(ValidationError):
        NotificationCreate(content="a" * 241, category="social", recipient_id=RECIPIENT_ID)

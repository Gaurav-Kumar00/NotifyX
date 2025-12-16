from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_notification_service
from app.models.notification import NotificationCreate
from app.services.notification_service import (
    NotificationNotFailedError,
    NotificationNotFoundError,
    NotificationService,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_notification(
    body: NotificationCreate,
    service: NotificationService = Depends(get_notification_service),
):
    notification = await service.create_notification(body)
    return {"notification": notification}


@router.get("/id/{notification_id}")
async def get_notification(
    notification_id: str,
    service: NotificationService = Depends(get_notification_service),
):
    try:
        notification = await service.get_by_id(notification_id)
    except NotificationNotFoundError:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"notification": notification}


@router.patch("/id/{notification_id}/retry")
async def retry_notification(
    notification_id: str,
    service: NotificationService = Depends(get_notification_service),
):
    try:
        notification = await service.retry_notification(notification_id)
    except NotificationNotFoundError:
        raise HTTPException(status_code=404, detail="Notification not found")
    except NotificationNotFailedError:
        raise HTTPException(status_code=409, detail="Only failed notifications can be retried")
    return {"notification": notification}


@router.get("/{recipient_id}/count")
async def count_by_recipient(
    recipient_id: UUID,
    service: NotificationService = Depends(get_notification_service),
):
    count = await service.count_by_recipient(str(recipient_id))
    return {"count": count}


@router.get("/{recipient_id}")
async def get_by_recipient(
    recipient_id: UUID,
    service: NotificationService = Depends(get_notification_service),
):
    notifications = await service.get_by_recipient(str(recipient_id))
    return {"notifications": notifications}

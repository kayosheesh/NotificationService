
from fastapi import APIRouter, HTTPException

from app.models.notification import NotificationCreate
from app.services.notification_service import (
    create_notification,
    get_notification
)
from app.services.rabbitmq_service import publish_notification

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.post("/")
async def send_notification(data: NotificationCreate):
    try:
        notification = create_notification(
            recipient=data.recipient,
            message=data.message
        )

        notification_id = str(notification["_id"])

        await publish_notification(notification_id)

        return {
            "id": notification_id,
            "recipient": notification["recipient"],
            "message": notification["message"],
            "status": notification["status"],
            "created_at": notification["created_at"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/{notification_id}")
async def read_notification(notification_id: str):
    notification = get_notification(notification_id)

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Уведомление не найдено"
        )

    return {
        "id": str(notification["_id"]),
        "recipient": notification["recipient"],
        "message": notification["message"],
        "status": notification["status"],
        "created_at": notification["created_at"]
    }

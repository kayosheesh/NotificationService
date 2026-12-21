
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.chat_service import (
    get_all_chats,
    get_all_groups,
    get_notification_history,
    create_group,
    delete_group,
    add_chat_to_group,
    remove_chat_from_group,
    get_group_chat_ids
)

from app.models.notification import NotificationCreate, GroupCreate

from app.services.notification_service import (
    create_notification,
    get_notification
)

from app.services.rabbitmq_service import publish_notification


class GroupNotificationCreate(BaseModel):
    message: str = Field(
        min_length=1,
        description="Текст уведомления"
    )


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


@router.get("/chats")
async def read_chats():
    return get_all_chats()


@router.get("/groups")
async def read_groups():
    return get_all_groups()


@router.post("/groups")
async def add_group(data: GroupCreate):
    try:
        return create_group(
            name=data.name,
            description=data.description
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.delete("/groups/{group_id}")
async def delete_existing_group(group_id: str):
    try:
        return delete_group(group_id=group_id)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/groups/{group_id}/members")
async def add_group_member(group_id: str, chat_id: str):
    try:
        return add_chat_to_group(
            group_id=group_id,
            chat_id=chat_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/groups/{group_id}/send")
async def send_group_notification(
    group_id: str,
    data: GroupNotificationCreate
):
    try:
        chat_ids = get_group_chat_ids(group_id)

        if not chat_ids:
            raise HTTPException(
                status_code=400,
                detail="В группе нет участников"
            )

        sent_count = 0
        notification_ids = []

        for chat_id in chat_ids:
            notification = create_notification(
                recipient=chat_id,
                message=data.message
            )

            notification_id = str(notification["_id"])

            await publish_notification(notification_id)

            notification_ids.append(notification_id)
            sent_count += 1

        return {
            "message": "Уведомления добавлены в очередь",
            "group_id": group_id,
            "recipients_count": sent_count,
            "notification_ids": notification_ids
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.delete("/groups/{group_id}/members/{chat_id}")
async def delete_group_member(group_id: str, chat_id: str):
    try:
        return remove_chat_from_group(
            group_id=group_id,
            chat_id=chat_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/history")
async def read_notification_history():
    return get_notification_history()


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

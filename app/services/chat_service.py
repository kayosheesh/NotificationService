
from datetime import datetime, timezone

from bson import ObjectId

from app.database.mongodb import (
    chats_collection,
    notifications_collection,
    groups_collection
)


def get_all_chats():
    chats = chats_collection.find().sort("first_name", 1)

    return [
        {
            "chat_id": chat["chat_id"],
            "first_name": chat.get("first_name"),
            "last_name": chat.get("last_name"),
            "username": chat.get("username"),
            "group_ids": chat.get("group_ids", [])
        }
        for chat in chats
    ]


def get_all_groups():
    groups = groups_collection.find().sort("name", 1)

    return [
        {
            "id": str(group["_id"]),
            "name": group["name"],
            "description": group.get("description", "")
        }
        for group in groups
    ]


def create_group(name: str, description: str = ""):
    name = name.strip()
    description = description.strip()

    if not name:
        raise ValueError("Название группы не может быть пустым")

    existing_group = groups_collection.find_one({
        "name": name
    })

    if existing_group:
        raise ValueError("Группа с таким названием уже существует")

    group = {
        "name": name,
        "description": description,
        "created_at": datetime.now(timezone.utc)
    }

    result = groups_collection.insert_one(group)

    return {
        "id": str(result.inserted_id),
        "name": group["name"],
        "description": group["description"],
        "created_at": group["created_at"]
    }


def delete_group(group_id: str):
    if not ObjectId.is_valid(group_id):
        raise ValueError("Некорректный ID группы")

    group = groups_collection.find_one({
        "_id": ObjectId(group_id)
    })

    if not group:
        raise ValueError("Группа не найдена")

    chats_collection.update_many(
        {"group_ids": group_id},
        {"$pull": {"group_ids": group_id}}
    )

    groups_collection.delete_one({
        "_id": ObjectId(group_id)
    })

    return {
        "message": "Группа успешно удалена",
        "group_id": group_id
    }


def add_chat_to_group(group_id: str, chat_id: str):
    if not ObjectId.is_valid(group_id):
        raise ValueError("Некорректный ID группы")

    group = groups_collection.find_one({
        "_id": ObjectId(group_id)
    })

    if not group:
        raise ValueError("Группа не найдена")

    chat = chats_collection.find_one({
        "chat_id": chat_id
    })

    if not chat:
        raise ValueError("Получатель не найден")

    chats_collection.update_one(
        {"chat_id": chat_id},
        {"$addToSet": {"group_ids": group_id}}
    )

    return {
        "message": "Получатель добавлен в группу",
        "group_id": group_id,
        "chat_id": chat_id
    }


def remove_chat_from_group(group_id: str, chat_id: str):
    if not ObjectId.is_valid(group_id):
        raise ValueError("Некорректный ID группы")

    group = groups_collection.find_one({
        "_id": ObjectId(group_id)
    })

    if not group:
        raise ValueError("Группа не найдена")

    chat = chats_collection.find_one({
        "chat_id": chat_id
    })

    if not chat:
        raise ValueError("Получатель не найден")

    chats_collection.update_one(
        {"chat_id": chat_id},
        {"$pull": {"group_ids": group_id}}
    )

    return {
        "message": "Получатель удалён из группы",
        "group_id": group_id,
        "chat_id": chat_id
    }


def get_notification_history():
    notifications = notifications_collection.find().sort(
        "created_at", -1
    ).limit(100)

    history = []

    for notification in notifications:
        chat = chats_collection.find_one({
            "chat_id": notification["recipient"]
        })

        name = "Неизвестный пользователь"

        if chat:
            name = " ".join(
                part for part in [
                    chat.get("first_name"),
                    chat.get("last_name")
                ] if part
            ) or name

        history.append({
            "id": str(notification["_id"]),
            "name": name,
            "message": notification["message"],
            "status": notification["status"]
        })

    return history


def get_group_chat_ids(group_id: str):
    if not ObjectId.is_valid(group_id):
        raise ValueError("Некорректный ID группы")

    group = groups_collection.find_one({
        "_id": ObjectId(group_id)
    })

    if not group:
        raise ValueError("Группа не найдена")

    chats = chats_collection.find({
        "group_ids": group_id
    })

    chat_ids = list(dict.fromkeys(
        chat["chat_id"] for chat in chats
    ))

    return chat_ids


from datetime import datetime, timezone
from bson import ObjectId

from app.database.mongodb import notifications_collection


def create_notification(recipient: str, message: str):
    notification = {
        "recipient": recipient,
        "message": message,
        "status": "pending",
        "created_at": datetime.now(timezone.utc)
    }

    result = notifications_collection.insert_one(notification)

    notification["_id"] = result.inserted_id

    return notification


def get_notification(notification_id: str):
    if not ObjectId.is_valid(notification_id):
        return None

    notification = notifications_collection.find_one({
        "_id": ObjectId(notification_id)
    })

    return notification


import asyncio
import json

import aio_pika
from bson import ObjectId

from app.database.mongodb import notifications_collection
from app.services.rabbitmq_service import RABBITMQ_URL
from worker.telegram_sender import send_telegram_message




MAX_ATTEMPTS = 3
RETRY_DELAY = 3


async def process_notification(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body.decode("utf-8"))
        notification_id = data["notification_id"]

        print(f"Получено уведомление: {notification_id}")

        notification = notifications_collection.find_one({
            "_id": ObjectId(notification_id)
        })

        if notification is None:
            print("Уведомление не найдено в MongoDB")
            return

        notifications_collection.update_one(
            {"_id": ObjectId(notification_id)},
            {"$set": {"status": "processing"}}
        )

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                print(f"Попытка отправки: {attempt}/{MAX_ATTEMPTS}")

                await send_telegram_message(
                    chat_id=notification["recipient"],
                    message=notification["message"]
                )

                notifications_collection.update_one(
                    {"_id": ObjectId(notification_id)},
                    {"$set": {"status": "sent"}}
                )

                print("Уведомление успешно отправлено в Telegram")
                return

            except Exception as error:
                print(f"Ошибка отправки: {error}")

                if attempt < MAX_ATTEMPTS:
                    print(f"Повтор через {RETRY_DELAY} секунды...")
                    await asyncio.sleep(RETRY_DELAY)
                else:
                    notifications_collection.update_one(
                        {"_id": ObjectId(notification_id)},
                        {"$set": {"status": "failed"}}
                    )

                    print("Все попытки исчерпаны. Статус: failed")


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()

    await channel.set_qos(prefetch_count=1)

    queue = await channel.declare_queue(
        "notifications",
        durable=True
    )

    print("Worker запущен. Ожидание уведомлений...")

    await queue.consume(process_notification)

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())

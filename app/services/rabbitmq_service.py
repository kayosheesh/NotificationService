
import os
import json

import aio_pika
from dotenv import load_dotenv

load_dotenv()

RABBITMQ_URL = os.getenv("RABBITMQ_URL")

connection = None
channel = None
notifications_queue = None


async def connect_rabbitmq():
    global connection, channel, notifications_queue

    connection = await aio_pika.connect_robust(RABBITMQ_URL)

    channel = await connection.channel()

    notifications_queue = await channel.declare_queue(
        "notifications",
        durable=True
    )


async def close_rabbitmq():
    global connection

    if connection and not connection.is_closed:
        await connection.close()

async def publish_notification(notification_id: str):
    message = aio_pika.Message(
        body=json.dumps({
            "notification_id": notification_id
        }).encode("utf-8"),
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT
    )

    await channel.default_exchange.publish(
        message,
        routing_key="notifications"
    )
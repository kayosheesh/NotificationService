
import asyncio
import os

import httpx
from dotenv import load_dotenv

from app.database.mongodb import chats_collection

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

TELEGRAM_API_URL = (
    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
)


async def save_chat(user):
    chat_id = str(user["id"])

    chat_data = {
        "chat_id": chat_id,
        "first_name": user.get("first_name"),
        "last_name": user.get("last_name"),
        "username": user.get("username")
    }

    chats_collection.update_one(
        {"chat_id": chat_id},
        {"$set": chat_data},
        upsert=True
    )


async def main():
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN не найден в .env")

    offset = None

    print("Telegram Updates запущен. Ожидание команд /start...")

    async with httpx.AsyncClient(timeout=35) as client:
        while True:
            try:
                response = await client.get(
                    f"{TELEGRAM_API_URL}/getUpdates",
                    params={
                        "offset": offset,
                        "timeout": 30
                    }
                )

                response.raise_for_status()
                data = response.json()

                if not data.get("ok"):
                    print("Ошибка Telegram API:", data.get("description"))
                    await asyncio.sleep(3)
                    continue

                for update in data["result"]:
                    offset = update["update_id"] + 1

                    message = update.get("message")

                    if not message:
                        continue

                    text = message.get("text", "")

                    if text.startswith("/start"):
                        user = message.get("from")

                        if user:
                            await save_chat(user)
                            print(
                                f"Пользователь сохранён: "
                                f"{user.get('first_name')} "
                                f"(@{user.get('username')})"
                            )

            except Exception as error:
                print("Ошибка получения Telegram Updates:", error)
                await asyncio.sleep(3)


if __name__ == "__main__":
    asyncio.run(main())

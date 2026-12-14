
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("TELEGRAM_BOT_TOKEN")

if not token:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден в .env")

url = f"https://api.telegram.org/bot{token}/getUpdates"

response = httpx.get(url, timeout=10)
data = response.json()

if not data.get("ok"):
    print("Ошибка:", data)
else:
    for update in data["result"]:
        if "message" in update:
            chat = update["message"]["chat"]
            print("Chat ID:", chat["id"])

import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE")

client = MongoClient(MONGODB_URL)

database = client[MONGODB_DATABASE]

# Коллекции MongoDB
notifications_collection = database["notifications"]
chats_collection = database["chats"]
groups_collection = database["groups"]


def check_mongodb():
    client.admin.command("ping")
    return True

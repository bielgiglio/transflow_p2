from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URI = f"mongodb://{os.getenv('MONGO_HOST','mongo')}:{os.getenv('MONGO_PORT',27017)}"
DB_NAME = os.getenv('MONGO_DB', 'transflow_db')

_client = None

def get_client():
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(MONGO_URI)
    return _client

def get_db():
    return get_client()[DB_NAME]

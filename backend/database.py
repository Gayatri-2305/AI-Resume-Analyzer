import os
from pymongo import MongoClient
from pymongo.errors import PyMongoError

_client = None


def _collection():
    global _client
    uri = os.getenv("MONGODB_URI", "").strip()
    if not uri:
        return None
    try:
        if _client is None:
            _client = MongoClient(uri, serverSelectionTimeoutMS=2000)
        _client.admin.command("ping")
        database_name = os.getenv("MONGODB_DATABASE", "resume_analyzer")
        return _client[database_name]["analyses"]
    except PyMongoError:
        return None


def save_analysis(result: dict) -> bool:
    collection = _collection()
    if collection is None:
        return False
    try:
        document = dict(result)
        document.pop("_id", None)
        collection.insert_one(document)
        return True
    except PyMongoError:
        return False


def get_recent_analyses(limit: int = 20) -> list[dict]:
    collection = _collection()
    if collection is None:
        return []
    try:
        documents = list(collection.find({}, {"_id": 0}).sort("created_at", -1).limit(limit))
        return documents
    except PyMongoError:
        return []

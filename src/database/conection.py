from pymongo import MongoClient
from pymongo.database import Database

from core.settings import settings


def get_database() -> Database:
    client: MongoClient = MongoClient(settings.mongodb_uri)
    return client[settings.mongodb_database]

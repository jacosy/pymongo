from pymongo import MongoClient
from pymongo.database import Database
from app.config import settings


class MongoDB:
    client: MongoClient = None
    database: Database = None


mongodb = MongoDB()


def connect_to_mongo():
    """Connect to MongoDB on application startup."""
    mongodb.client = MongoClient(settings.mongodb_url)
    mongodb.database = mongodb.client[settings.mongodb_db_name]
    print(f"Connected to MongoDB at {settings.mongodb_url}")


def close_mongo_connection():
    """Close MongoDB connection on application shutdown."""
    if mongodb.client:
        mongodb.client.close()
        print("Closed MongoDB connection")


def get_database() -> Database:
    """Get database instance."""
    return mongodb.database

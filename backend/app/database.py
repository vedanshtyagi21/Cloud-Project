"""MongoDB client lifecycle helpers."""

from pymongo import MongoClient
from pymongo.database import Database

from app.config import settings


client: MongoClient | None = None
database: Database | None = None


def connect_to_mongodb() -> Database:
    """Connect to MongoDB and return the configured application database."""
    global client, database

    if client is None:
        client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
        # Force an early connection check so startup reports a bad URI clearly.
        client.admin.command("ping")
        database = client[settings.mongodb_database]

    if database is None:
        raise RuntimeError("MongoDB database was not initialized")

    return database


def get_database() -> Database:
    """Return the active database; connect lazily if needed."""
    if database is None:
        return connect_to_mongodb()
    return database


def close_mongodb_connection() -> None:
    """Close the MongoDB client when the API process shuts down."""
    global client, database

    if client is not None:
        client.close()
    client = None
    database = None

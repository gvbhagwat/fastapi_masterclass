"""
Database connection management for User Service.

This module handles:
- MongoDB connection lifecycle (startup/shutdown)
- Index creation
- Connection pooling
- Health checks

WHY: Separating DB logic from main.py keeps code clean and testable.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from .config import settings
import logging

logger = logging.getLogger(__name__)

# Global client (initialized on startup)
_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect_to_mongo():
    """
    Establish connection to MongoDB.
    
    Called during FastAPI startup event.
    Creates indexes to ensure data integrity and query performance.
    
    Time Complexity: O(1) for connection, O(n log n) for index creation
    """
    global _client, _db
    
    logger.info(f"Connecting to MongoDB at {settings.MONGO_URL}")
    _client = AsyncIOMotorClient(settings.MONGO_URL)
    _db = _client[settings.DB_NAME]
    
    # Create indexes
    logger.info("Creating indexes...")
    await _db.users.create_index("phone", unique=True)
    await _db.users.create_index("email", unique=True, sparse=True)
    
    # Sparse index: Allows multiple NULL values but enforces uniqueness for non-NULL
    # WHY: Not all users have emails, but if they do, it must be unique
    
    logger.info("Database connection established")


async def close_mongo_connection():
    """
    Close MongoDB connection gracefully.
    
    Called during FastAPI shutdown event.
    Ensures no hanging connections.
    """
    global _client
    
    if _client:
        logger.info("Closing MongoDB connection")
        _client.close()
        logger.info("MongoDB connection closed")


def get_database() -> AsyncIOMotorDatabase:
    """
    Get database instance.
    
    Used as a FastAPI dependency.
    
    Returns:
        AsyncIOMotorDatabase: The database instance
        
    Raises:
        RuntimeError: If database not initialized
    """
    if _db is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongo() first.")
    return _db

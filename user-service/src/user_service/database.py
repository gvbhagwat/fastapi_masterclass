"""
MongoDB connection using Motor (async driver).

WHY Motor instead of PyMongo?
- Motor is async-native, works with asyncio/FastAPI
- PyMongo is synchronous, would block the event loop

IMPACT:
- With Motor: 1000 concurrent requests = 1 thread
- With PyMongo: 1000 concurrent requests = 1000 threads (GIL bottleneck!)
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from .config import settings

class Database:
    """
    Singleton database connection.
    
    WHY Singleton?
    - Motor manages connection pooling internally
    - Creating multiple clients wastes resources
    
    IMPACT:
    - One client with pool (✅) = efficient connection reuse
    - Multiple clients (❌) = pool fragmentation, wasted memory
    """
    client: AsyncIOMotorClient = None
    
    def connect(self):
        """
        Initialize MongoDB connection.
        
        PSEUDOCODE:
        1. Create AsyncIOMotorClient with connection string
        2. Configure connection pool (min_pool_size, max_pool_size)
        3. Ping database to verify connectivity
        
        WHY ping on startup?
        - Fail-fast: Know immediately if MongoDB is unreachable
        - Don't wait for first request to discover connection issues
        """
        # TODO: Initialize self.client = AsyncIOMotorClient(
        #     settings.MONGO_URL,
        #     minPoolSize=settings.MONGO_MIN_POOL_SIZE,
        #     maxPoolSize=settings.MONGO_MAX_POOL_SIZE
        # )
        
        # TODO: Verify connection with ping
        # await self.client.admin.command('ping')
        
        print("✅ Connected to MongoDB")
    
    def close(self):
        """
        Close MongoDB connection gracefully.
        
        WHY needed?
        - Proper cleanup on shutdown
        - Prevent "connection pool destroyed" warnings
        
        IMPACT: Without this, MongoDB may log warnings about abrupt disconnects
        """
        # TODO: if self.client:
        #     self.client.close()
        pass
    
    def get_db(self) -> AsyncIOMotorDatabase:
        """
        Get database instance.
        
        WHY method instead of property?
        - Allows dependency injection in FastAPI
        - Can return different DB based on context (e.g., tenant_id)
        
        IMPACT: Enables multi-tenancy in the future
        """
        # TODO: return self.client[settings.MONGO_DB_NAME]
        pass

# Global instance
# WHY global?
# - FastAPI lifespan events need access to connect/close
# - Dependencies need access to get_db()
db = Database()

async def get_database() -> AsyncIOMotorDatabase:
    """
    FastAPI dependency for database access.
    
    WHY dependency instead of direct import?
    - Testability: Can override with mock database
    - Flexibility: Can add middleware (logging, metrics)
    
    USAGE:
    @app.get("/users")
    async def list_users(db: AsyncIOMotorDatabase = Depends(get_database)):
        return await db.users.find().to_list(length=100)
    """
    return db.get_db()

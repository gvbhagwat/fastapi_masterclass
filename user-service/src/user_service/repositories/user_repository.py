"""
User repository (data access layer).

WHY Repository Pattern?
- Separation of Concerns: Business logic doesn't know about MongoDB queries
- Testability: Can mock repository in tests
- Flexibility: Can swap MongoDB for Postgres without changing service layer

IMPACT:
- With Repository: Change DB = change 1 file
- Without Repository: Change DB = change 50 files (scattered queries)
"""

from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, List
from ..models import User, UserRole

class UserRepository:
    """
    Data access layer for User entity.
    
    DATA STRUCTURES USED:
    1. MongoDB B-Tree Index on "email" (O(log n) lookup)
    2. Compound Index on (role, is_active) (O(log n) filtered queries)
    
    WHY these indexes?
    - email: Login queries (most frequent operation)
    - (role, is_active): Admin dashboard "list active managers" query
    
    IMPACT: Without indexes, queries are O(n) - full collection scan!
    """
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.users
        # TODO: Create indexes on startup
        # await self.collection.create_index("email", unique=True)
        # await self.collection.create_index([("role", 1), ("is_active", 1)])
    
    async def create(self, user: User) -> User:
        """
        Insert user into MongoDB.
        
        PSEUDOCODE:
        1. Convert Pydantic model to dict (model_dump)
        2. Use by_alias=True to convert "id" → "_id"
        3. Insert document with insert_one()
        4. Return user object
        
        TIME COMPLEXITY: O(log n)
        - MongoDB B-Tree insert
        - UUIDv7: Sequential insert (fast!)
        
        ERROR HANDLING:
        - Duplicate email: MongoDB raises DuplicateKeyError
        - Catch and re-raise as "Email already exists"
        
        WHY catch and re-raise?
        - Don't leak MongoDB internals to API layer
        - Return user-friendly error messages
        """
        # TODO: 
        # try:
        #     doc = user.model_dump(by_alias=True)
        #     await self.collection.insert_one(doc)
        #     return user
        # except DuplicateKeyError:
        #     raise ValueError("Email already exists")
        pass
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email (for login).
        
        PSEUDOCODE:
        1. Query: db.users.find_one({"email": email})
        2. MongoDB uses B-Tree index (O(log n))
        3. If found, convert dict → Pydantic model
        4. Return User or None
        
        INDEX USAGE:
        - Uses index: "email_1"
        - Execution time: ~1-5ms (indexed)
        - Without index: ~50-200ms (collection scan)
        
        INSIGHT:
        - Check explain plan: await collection.find(...).explain()
        - Look for "indexName": "email_1" in output
        """
        # TODO:
        # doc = await self.collection.find_one({"email": email})
        # return User(**doc) if doc else None
        pass
    
    async def find_by_id(self, user_id: str) -> Optional[User]:
        """
        Find user by ID.
        
        INDEX USAGE:
        - Uses primary key (_id) - automatically indexed
        - Execution time: ~1ms (fastest possible query!)
        
        WHY so fast?
        - _id is clustered index (data stored with index)
        - Single disk seek (no separate index + data lookup)
        """
        # TODO:
        # doc = await self.collection.find_one({"_id": user_id})
        # return User(**doc) if doc else None
        pass
    
    async def list_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        List users with pagination.
        
        PSEUDOCODE:
        1. Create cursor: collection.find()
        2. Apply skip (offset)
        3. Apply limit (page size)
        4. Iterate with async for (Motor-specific!)
        5. Convert each doc to User
        
        PAGINATION STRATEGIES:
        1. Offset-based (skip/limit):
           - ✅ Simple
           - ❌ Slow for large offsets (skip 1M = O(n)!)
        
        2. Cursor-based (better for large datasets):
           - find({"_id": {"$gt": last_id}}).limit(100)
           - ✅ Fast (uses index)
           - ❌ More complex
        
        WHY offset for now?
        - User count < 100k (offset is acceptable)
        - Cursor-based can be added later if needed
        """
        # TODO:
        # cursor = self.collection.find().skip(skip).limit(limit)
        # users = []
        # async for doc in cursor:
        #     users.append(User(**doc))
        # return users
        pass
    
    async def update(self, user_id: str, update_data: dict) -> bool:
        """
        Update user fields.
        
        PSEUDOCODE:
        1. Use $set operator (MongoDB update syntax)
        2. Add updated_at timestamp
        3. Execute update_one()
        4. Return True if modified, False if not found
        
        WHY $set instead of replace?
        - $set: Updates only specified fields (efficient)
        - replace: Replaces entire document (dangerous!)
        
        EXAMPLE:
        update(user_id, {"full_name": "New Name"})
        → $set: {full_name: "New Name", updated_at: <now>}
        """
        # TODO:
        # update_data["updated_at"] = datetime.now()
        # result = await self.collection.update_one(
        #     {"_id": user_id},
        #     {"$set": update_data}
        # )
        # return result.modified_count > 0
        pass
    
    async def delete(self, user_id: str) -> bool:
        """
        Delete user (soft delete in production!).
        
        NOTE: In production, prefer soft delete:
        - update(user_id, {"is_active": False, "deleted_at": now()})
        
        WHY soft delete?
        - Audit trail (who deleted what, when?)
        - Data recovery (accidental deletes)
        - Foreign key integrity (leads still reference this user)
        
        IMPACT:
        - Hard delete: User data lost forever
        - Soft delete: Can restore, analyze, comply with regulations
        """
        # TODO:
        # result = await self.collection.delete_one({"_id": user_id})
        # return result.deleted_count > 0
        pass

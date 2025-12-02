"""
FastAPI Dependencies: Dependency Injection Wiring

WHY This File?
- Centralized DI configuration
- Easy to override in tests
- FastAPI's Depends() pulls from here

INTERVIEW QUESTION:
"How does FastAPI's dependency injection work?"
ANSWER: "FastAPI uses callable objects and inspects type hints to resolve dependencies automatically."
"""

from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from .database import get_database
from .repositories.user_repository import UserRepository
from .repositories.event_repository import EventRepository
from .services.user_service import UserService

# ============================================
# Repository Dependencies
# ============================================

def get_user_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> UserRepository:
    """
    Factory function for UserRepository.
    
    WHY factory function?
    - Creates new instance per request
    - Dependency chain: API → Service → Repository → Database
    
    ALTERNATIVE: Singleton
    - Store repository in app.state (shared across requests)
    - Pro: Slightly faster (no object creation)
    - Con: Harder to test (global state)
    
    DECISION: Factory (better for testing)
    """
    # TODO:
    # return UserRepository(db)
    pass

def get_event_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> EventRepository:
    """Factory for EventRepository."""
    # TODO:
    # return EventRepository(db)
    pass

# ============================================
# Service Dependencies
# ============================================

def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
    event_repo: EventRepository = Depends(get_event_repository)
) -> UserService:
    """
    Factory for UserService.
    
    DEPENDENCY GRAPH:
    get_user_service
      ├── Depends(get_user_repository)
      │     └── Depends(get_database)
      └── Depends(get_event_repository)
            └── Depends(get_database)
    
    FastAPI resolves this automatically!
    
    TIME COMPLEXITY: O(1) per request
    - FastAPI caches dependencies within request scope
    - get_database() called once, reused by both repos
    
    INTERVIEW INSIGHT:
    "This is similar to Spring's @Autowired or Angular's DI system."
    """
    # TODO:
    # return UserService(user_repo, event_repo)
    pass

# ============================================
# Testing Override Example
# ============================================

"""
How to override dependencies in tests:

from fastapi.testclient import TestClient

# Create mock repository
class MockUserRepository:
    async def find_by_email(self, email):
        return None  # Simulate user not found

# Override dependency
app.dependency_overrides[get_user_repository] = lambda: MockUserRepository()

# Now all API calls use mock!
client = TestClient(app)
response = client.post("/api/v1/users/login", json={...})
"""

# ============================================
# Performance Optimization (Advanced)
# ============================================

"""
CACHING DEPENDENCIES (for expensive operations):

from functools import lru_cache

@lru_cache()
def get_settings():
    return Settings()  # Load once, cache forever

But be careful with async dependencies!
lru_cache doesn't work with async functions.

Use aiocache instead:
from aiocache import cached

@cached(ttl=300)  # 5 minutes
async def get_expensive_config():
    return await fetch_from_config_service()
"""

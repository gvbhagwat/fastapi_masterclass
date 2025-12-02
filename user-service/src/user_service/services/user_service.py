"""
User Service: Business Logic Layer

WHY Service Layer?
- Separates business logic from HTTP concerns (API layer)
- Reusable across multiple endpoints (or even CLI commands)
- Testable without FastAPI (just mock repositories)

INTERVIEW TIP:
"Where do you put business logic in a layered architecture?"
ANSWER: "Service layer, between API and Repository layers."
"""

from typing import Optional
from datetime import timedelta
from .models import User, UserCreate, UserLogin, UserRole, TokenResponse
from .repositories.user_repository import UserRepository
from .repositories.event_repository import EventRepository
from .auth import hash_password, verify_password, create_access_token
from .config import settings

class UserService:
    """
    Business logic for User operations.
    
    DESIGN PATTERN: Facade Pattern
    - Simplified interface to complex subsystem (auth, repo, events)
    - Orchestrates multiple repositories
    
    DESIGN PATTERN: Transaction Script
    - Each method is one business transaction
    - Example: register() = create user + log event + send welcome email
    """
    
    def __init__(
        self,
        user_repo: UserRepository,
        event_repo: EventRepository
    ):
        """
        Dependency Injection via constructor.
        
        WHY constructor injection?
        - Explicit dependencies (visible in signature)
        - Immutable after construction (thread-safe!)
        - Easy to test (pass mocks in __init__)
        
        ALTERNATIVE: Property injection (@property)
        - More flexible but harder to test
        """
        self.user_repo = user_repo
        self.event_repo = event_repo
    
    async def register(self, user_create: UserCreate) -> User:
        """
        Register a new user.
        
        PSEUDOCODE:
        1. Check if email already exists
        2. Hash password (bcrypt)
        3. Create user entity
        4. Save to database
        5. Log registration event (analytics)
        6. Return user (without password!)
        
        BUSINESS RULES:
        - Email must be unique (enforced by DB index)
        - Password must be hashed (never store plain text!)
        - Default role: SALES_PERSON (principle of least privilege)
        
        ERROR CASES:
        - Duplicate email → ValueError("Email already exists")
        - Invalid email format → Pydantic catches this!
        - Weak password → Pydantic validator catches this!
        
        TIME COMPLEXITY: O(log n) - DB insert with index
        """
        # TODO:
        # 1. Check if user exists
        # existing = await self.user_repo.find_by_email(user_create.email)
        # if existing:
        #     raise ValueError("Email already exists")
        #
        # 2. Hash password
        # hashed_password = hash_password(user_create.password)
        #
        # 3. Create user entity
        # user = User(
        #     email=user_create.email,
        #     hashed_password=hashed_password,
        #     full_name=user_create.full_name,
        #     role=UserRole.SALES_PERSON  # Default role
        # )
        #
        # 4. Save to DB
        # created_user = await self.user_repo.create(user)
        #
        # 5. Log event
        # await self.event_repo.log_event(
        #     user_id=created_user.id,
        #     event_type="registration",
        #     event_data={"email": created_user.email}
        # )
        #
        # 6. Return
        # return created_user
        pass
    
    async def login(self, credentials: UserLogin, ip_address: str) -> TokenResponse:
        """
        Authenticate user and return JWT token.
        
        PSEUDOCODE:
        1. Find user by email
        2. Verify password (bcrypt compare)
        3. Generate JWT token
        4. Log login event (success or failure)
        5. Return token
        
        SECURITY CONSIDERATIONS:
        - Timing attack mitigation: Always hash password (even if user not found)
        - Don't leak info: Same error for "user not found" and "wrong password"
        - Rate limiting: Should be enforced at API layer (SlowAPI)
        - Brute force: Log failed attempts, lock account after N failures
        
        WHY log IP?
        - Security monitoring (detect suspicious logins)
        - Compliance (GDPR audit logs)
        - UX (show "login from new device")
        
        TIME COMPLEXITY: O(log n) - DB lookup + O(1) bcrypt verify
        """
        # TODO:
        # 1. Find user
        # user = await self.user_repo.find_by_email(credentials.email)
        # if not user:
        #     # Log failed attempt
        #     await self.event_repo.log_event(
        #         user_id=None,
        #         event_type="login_failure",
        #         event_data={"email": credentials.email, "reason": "user_not_found"}
        #     )
        #     raise ValueError("Invalid credentials")
        #
        # 2. Verify password
        # if not verify_password(credentials.password, user.hashed_password):
        #     await self.event_repo.log_event(
        #         user_id=user.id,
        #         event_type="login_failure",
        #         event_data={"email": credentials.email, "reason": "wrong_password"}
        #     )
        #     raise ValueError("Invalid credentials")
        #
        # 3. Check if user is active
        # if not user.is_active:
        #     raise ValueError("Account is inactive")
        #
        # 4. Generate token
        # token_data = {"user_id": user.id, "role": user.role.value}
        # access_token = create_access_token(
        #     token_data,
        #     expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        # )
        #
        # 5. Log success
        # await self.event_repo.log_event(
        #     user_id=user.id,
        #     event_type="login_success",
        #     event_data={"ip": ip_address}
        # )
        #
        # 6. Return token
        # return TokenResponse(access_token=access_token, token_type="bearer")
        pass
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.
        
        PSEUDOCODE:
        1. Query repository
        2. Return user or None
        
        CACHING OPPORTUNITY:
        - User data changes infrequently
        - Cache in Redis with 15min TTL
        - Invalidate on update/delete
        
        OPTIMIZATION:
        # from functools import lru_cache
        # @lru_cache(maxsize=128)
        # async def get_user_cached(user_id: str):
        #     return await self.user_repo.find_by_id(user_id)
        #
        # BUT: lru_cache doesn't work with async!
        # Use aiocache or Redis instead
        """
        # TODO:
        # return await self.user_repo.find_by_id(user_id)
        pass
    
    async def update_user(self, user_id: str, update_data: dict) -> User:
        """
        Update user profile.
        
        PSEUDOCODE:
        1. Validate user exists
        2. Sanitize update_data (remove protected fields)
        3. Update in database
        4. Log event
        5. Return updated user
        
        SECURITY:
        - Don't allow updating: id, role, hashed_password
        - Only admin can change role
        - Use separate endpoint for password change
        
        BUSINESS RULE:
        - Email change requires re-verification (send email)
        - We're skipping this for simplicity
        """
        # TODO:
        # 1. Check user exists
        # user = await self.user_repo.find_by_id(user_id)
        # if not user:
        #     raise ValueError("User not found")
        #
        # 2. Sanitize (remove protected fields)
        # protected_fields = {"id", "_id", "hashed_password", "role", "created_at"}
        # safe_data = {k: v for k, v in update_data.items() if k not in protected_fields}
        #
        # 3. Update
        # success = await self.user_repo.update(user_id, safe_data)
        # if not success:
        #     raise ValueError("Update failed")
        #
        # 4. Get updated user
        # updated_user = await self.user_repo.find_by_id(user_id)
        #
        # 5. Log event
        # await self.event_repo.log_event(
        #     user_id=user_id,
        #     event_type="profile_updated",
        #     event_data={"fields": list(safe_data.keys())}
        # )
        #
        # return updated_user
        pass
    
    async def delete_user(self, user_id: str) -> bool:
        """
        Delete user (soft delete in production!).
        
        PRODUCTION APPROACH: Soft Delete
        Instead of actual deletion:
        1. Set is_active = False
        2. Set deleted_at = now()
        3. Anonymize PII (GDPR "right to be forgotten")
        
        WHY Soft Delete?
        - Audit trail (who deleted what, when?)
        - Data recovery (accidental deletes)
        - Foreign key integrity (leads still reference user)
        - Compliance (need to prove deletion for GDPR)
        
        HARD DELETE (for demo only):
        """
        # TODO:
        # # Production: Soft delete
        # # await self.user_repo.update(user_id, {
        # #     "is_active": False,
        # #     "deleted_at": datetime.now()
        # # })
        #
        # # Demo: Hard delete
        # success = await self.user_repo.delete(user_id)
        #
        # # Log event
        # await self.event_repo.log_event(
        #     user_id=user_id,
        #     event_type="user_deleted",
        #     event_data={}
        # )
        #
        # return success
        pass
    
    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        """
        List all users (admin only - enforced by RBAC at API layer).
        
        PAGINATION:
        - Offset-based (skip/limit)
        - Alternative: Cursor-based (better for large datasets)
        
        OPTIMIZATION:
        - Add filters (role, is_active)
        - Add sorting (created_at DESC)
        - Use projection (only return needed fields)
        """
        # TODO:
        # return await self.user_repo.list_all(skip=skip, limit=limit)
        pass

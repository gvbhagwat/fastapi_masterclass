"""
RBAC implementation for User Service.

This should be in Module 1, not Module 6!

INTERVIEW INSIGHT:
"How do you implement authorization in a microservice?"
- Show this file
- Explain dependency injection
- Discuss caching strategy
"""

from fastapi import Depends, HTTPException, status, Request
from typing import List, Optional
from .models import User, UserRole
from .auth import decode_access_token

# ============================================
# STEP 1: Get Current User from JWT
# ============================================

async def get_current_user(request: Request) -> User:
    """
    Extract and validate user from JWT token.
    
    PSEUDOCODE:
    1. Get Authorization header
    2. Extract token (format: "Bearer <token>")
    3. Decode JWT (verify signature, check expiry)
    4. Get user_id from token payload
    5. Query database for user
    6. Return User object
    
    ERROR CASES:
    - No header: 401 Unauthorized
    - Invalid token: 401 Unauthorized
    - Expired token: 401 Unauthorized
    - User not found: 401 Unauthorized
    - User inactive: 403 Forbidden
    
    OPTIMIZATION:
    - Cache user in Redis (key: token, value: user_json)
    - TTL: Same as token expiry
    - IMPACT: 10ms → 1ms per request
    
    DATA STRUCTURE:
    - Redis: Hash table (O(1) lookup)
    - Alternative: LRU cache in-memory (but not shared across workers)
    """
    # TODO:
    # 1. Get header
    # authorization = request.headers.get("Authorization")
    # if not authorization or not authorization.startswith("Bearer "):
    #     raise HTTPException(status_code=401, detail="Missing token")
    #
    # 2. Extract token
    # token = authorization.replace("Bearer ", "")
    #
    # 3. Decode
    # try:
    #     payload = decode_access_token(token)
    #     user_id = payload.get("user_id")
    # except ValueError:
    #     raise HTTPException(status_code=401, detail="Invalid token")
    #
    # 4. Get user from DB (or cache)
    # user = await user_repository.find_by_id(user_id)
    # if not user:
    #     raise HTTPException(status_code=401, detail="User not found")
    # if not user.is_active:
    #     raise HTTPException(status_code=403, detail="User inactive")
    #
    # 5. Return
    # return user
    pass

# ============================================
# STEP 2: Role-Based Access Control
# ============================================

class RequireRole:
    """
    RBAC dependency (Pythonic approach).
    
    DESIGN PATTERN: Strategy Pattern
    - Different authorization strategies (role-based, permission-based, etc.)
    - Easily swap implementations
    
    INTERVIEW TIP:
    "Why callable class instead of function?"
    - State: Store allowed_roles
    - Testability: Can mock the class
    - Extensibility: Can add check_permission(), check_owner(), etc.
    """
    
    def __init__(self, allowed_roles: List[UserRole]):
        """
        Initialize with allowed roles.
        
        EXAMPLE:
        admin_only = RequireRole([UserRole.ADMIN])
        sales_only = RequireRole([UserRole.SALES_MANAGER, UserRole.SALES_PERSON])
        """
        self.allowed_roles = allowed_roles
    
    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """
        Check if user has required role.
        
        PSEUDOCODE:
        1. FastAPI automatically calls get_current_user() (dependency chain)
        2. Check if user.role in self.allowed_roles
        3. Raise 403 if not authorized
        4. Return user if authorized
        
        WHY return user?
        - Allows chaining: Can access current_user in route handler
        - Avoid duplicate DB queries
        
        TIME COMPLEXITY: O(n) where n = len(allowed_roles)
        - Usually small (n < 5)
        - Could optimize with set: self.allowed_roles = set(allowed_roles)
        """
        # TODO:
        # if current_user.role not in self.allowed_roles:
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail=f"Access denied. Required roles: {[r.value for r in self.allowed_roles]}"
        #     )
        # return current_user
        pass

# ============================================
# STEP 3: Resource-Specific Authorization
# ============================================

class RequireOwnership:
    """
    Check if user owns the resource (Row-Level Security).
    
    USE CASE:
    - Sales person can only update their own leads
    - User can only update their own profile
    
    PATTERN: Strategy Pattern + Template Method
    
    INTERVIEW QUESTION:
    "How do you prevent users from accessing other users' data?"
    ANSWER: Implement ownership checks at the service layer.
    """
    
    def __init__(self, resource_type: str):
        """
        resource_type: "lead" | "user" | "task"
        """
        self.resource_type = resource_type
    
    async def __call__(
        self,
        resource_id: str,
        current_user: User = Depends(get_current_user)
    ) -> bool:
        """
        Check if user owns/can access resource.
        
        PSEUDOCODE:
        1. If user is admin: Always allow (bypass check)
        2. Query resource from DB
        3. Check ownership:
           - Lead: lead.assigned_to == current_user.id
           - User: user.id == current_user.id
        4. Raise 403 if not owner
        5. Return True if owner
        
        OPTIMIZATION:
        - Combine with main query (don't query twice!)
        - Example: find_one({"_id": id, "assigned_to": user_id})
        - If not found: Either doesn't exist OR not authorized (don't leak info!)
        """
        # TODO:
        # if current_user.role == UserRole.ADMIN:
        #     return True  # Admins bypass ownership check
        #
        # if self.resource_type == "user":
        #     if resource_id != current_user.id:
        #         raise HTTPException(status_code=403, detail="Not authorized")
        # elif self.resource_type == "lead":
        #     lead = await lead_repository.find_by_id(resource_id)
        #     if not lead or lead.assigned_to != current_user.id:
        #         raise HTTPException(status_code=403, detail="Not authorized")
        # return True
        pass

# ============================================
# STEP 4: Convenience Functions
# ============================================

# Pre-configured dependencies for common roles
admin_only = RequireRole([UserRole.ADMIN])
sales_team = RequireRole([UserRole.ADMIN, UserRole.SALES_MANAGER, UserRole.SALES_PERSON])
managers_only = RequireRole([UserRole.ADMIN, UserRole.SALES_MANAGER])

# USAGE in routes:
"""
from fastapi import APIRouter, Depends
from .rbac import admin_only, sales_team, RequireOwnership

router = APIRouter()

# Only admins
@router.post("/users", dependencies=[Depends(admin_only)])
async def create_user(user: UserCreate):
    ...

# Sales team
@router.get("/leads", dependencies=[Depends(sales_team)])
async def list_leads():
    ...

# Owner or admin
@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    _: bool = Depends(RequireOwnership("user"))
):
    ...
"""

# ============================================
# STEP 5: Audit Logging for Security
# ============================================

async def log_authorization_failure(
    user: Optional[User],
    resource: str,
    action: str,
    reason: str
):
    """
    Log failed authorization attempts.
    
    WHY?
    - Security monitoring (detect attackers)
    - Compliance (SOC 2, GDPR audit logs)
    - Debugging (why was user blocked?)
    
    WHAT TO LOG:
    - Timestamp
    - User ID
    - IP address
    - Resource + Action
    - Reason (missing role, not owner, etc.)
    
    WHERE TO STORE:
    - MongoDB: user_events collection
    - Elasticsearch: For searching/alerting
    - SIEM: Splunk, Datadog
    
    IMPACT:
    - Detect brute force
    - Identify confused users
    - Prove compliance
    """
    # TODO:
    # await event_repository.log_event(
    #     user_id=user.id if user else None,
    #     event_type="authorization_failure",
    #     event_data={
    #         "resource": resource,
    #         "action": action,
    #         "reason": reason,
    #         "ip": request.client.host
    #     }
    # )
    pass

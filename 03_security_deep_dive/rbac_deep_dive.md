"""
RBAC Deep Dive: Industry Standards & Implementation

This is FOUNDATIONAL - not Module 6!
RBAC must be designed BEFORE you write your first endpoint.

WHY?
- Refactoring security later = vulnerabilities slip through
- RBAC affects database schema, API design, testing strategy
- Interview question: "Design an authorization system" (common at FAANG!)
"""

# ============================================
# PART 1: RBAC Models (Industry Standards)
# ============================================

"""
1. SIMPLE RBAC (What most companies use)
   - Users have Roles
   - Roles have Permissions
   - Example: AWS IAM (simplified), GitHub teams

   User → Role → Permissions
   Alice → Admin → [create_user, delete_user, view_analytics]
   Bob → Sales → [view_leads, create_leads]

2. HIERARCHICAL RBAC (Better for complex orgs)
   - Roles can inherit from other roles
   - Example: AWS IAM with managed policies

   Admin
     ↓ inherits
   SalesManager
     ↓ inherits
   SalesPerson

3. ATTRIBUTE-BASED ACCESS CONTROL (ABAC) - Google Zanzibar
   - More flexible than RBAC
   - Rules based on attributes (time, location, device)
   - Example: "Allow if role=admin AND time=business_hours AND location=office"

4. POLICY-BASED (Casbin, OPA)
   - Define policies in DSL (Domain Specific Language)
   - Example: "p, alice, data1, read"
"""

# ============================================
# PART 2: Data Model (Choose ONE)
# ============================================

# APPROACH 1: Role as Enum (Simple - we're using this)
"""
✅ PROS:
- Simple to implement
- Fast to check (no DB query)
- Type-safe (Enum)

❌ CONS:
- Not dynamic (need code deploy to add roles)
- No fine-grained permissions

WHEN TO USE:
- Small team (<50 users)
- Fixed roles (SaaS product)
- Example: Stripe, SendGrid
"""

from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    SALES_MANAGER = "sales_manager"
    SALES_PERSON = "sales_person"

# MongoDB Document:
# {
#   "_id": "user-123",
#   "role": "admin"  # ← Stored as string
# }

# APPROACH 2: Role + Permissions (Better for enterprise)
"""
✅ PROS:
- Dynamic (admin can create roles via UI)
- Fine-grained (permission per resource)
- Scalable

❌ CONS:
- More complex
- Requires DB queries to check permissions

WHEN TO USE:
- Enterprise SaaS
- Multi-tenant
- Example: Salesforce, HubSpot
"""

# MongoDB Collections:
# users: {_id, role_ids: ["role-1", "role-2"]}
# roles: {_id, name: "SalesManager", permissions: ["leads:read", "leads:create"]}

# APPROACH 3: Casbin (Policy Engine)
"""
✅ PROS:
- Extremely flexible (RBAC, ABAC, ACL all supported)
- Used by Cloud providers (Alibaba Cloud)
- Battle-tested

❌ CONS:
- Learning curve
- Overkill for simple apps

WHEN TO USE:
- Complex authorization needs
- Multi-tenant with row-level security
"""

# Policy file (casbin_policy.csv):
# p, admin, *, *
# p, sales_manager, leads, read|create|update
# p, sales_person, leads, read

# ============================================
# PART 3: Pythonic Implementation
# ============================================

# PATTERN 1: Decorator-based (Pythonic!)
"""
WHY Decorators?
- Clean syntax
- Composable (stack multiple)
- FastAPI-friendly

IMPACT:
- Readable: @require_role("admin") vs if not check_role(): raise
- DRY: Don't repeat authorization logic
"""

from functools import wraps
from fastapi import HTTPException, status

def require_role(*allowed_roles: str):
    """
    Decorator for role-based access control.
    
    USAGE:
    @app.get("/admin/users")
    @require_role("admin")
    async def list_all_users():
        ...
    
    INTERVIEW TIP:
    - Explain how decorators work (closure, wraps)
    - Mention alternative: FastAPI dependencies (better!)
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # PSEUDOCODE:
            # 1. Get current user from JWT (in kwargs)
            # 2. Check if user.role in allowed_roles
            # 3. Raise 403 if unauthorized
            # 4. Call original function if authorized
            
            # current_user = kwargs.get("current_user")
            # if current_user.role not in allowed_roles:
            #     raise HTTPException(status_code=403, detail="Forbidden")
            # return await func(*args, **kwargs)
            pass
        return wrapper
    return decorator

# PATTERN 2: FastAPI Dependency (Better!)
"""
WHY Dependencies over Decorators?
- Dependency injection (testable!)
- Async-native
- OpenAPI documentation (Swagger shows lock icon)
- Can access request context

IMPACT:
- Testing: Override dependency with mock
- DRY: Reuse across routes
"""

from fastapi import Depends
from typing import List

class RBACDependency:
    """
    FastAPI dependency for RBAC.
    
    INTERVIEW QUESTION: "How do you implement RBAC in FastAPI?"
    ANSWER: Use FastAPI's dependency injection system with a callable class.
    
    WHY Callable class over function?
    - Stateful (store allowed_roles)
    - __call__ makes it work like a function
    - Can add methods (e.g., check_permission)
    """
    
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles
    
    async def __call__(self, current_user = Depends(get_current_user)):
        """
        PSEUDOCODE:
        1. FastAPI calls get_current_user() first (dependency chain)
        2. Gets User object from JWT
        3. Checks user.role in self.allowed_roles
        4. Raises 403 if unauthorized
        5. Returns True if authorized (or just passes)
        
        TIME COMPLEXITY: O(1)
        - role check is set lookup
        
        ALTERNATIVE: 
        - Cache permissions in Redis (if checking DB)
        - Use LRU cache for expensive permission checks
        """
        # if current_user.role not in self.allowed_roles:
        #     raise HTTPException(
        #         status_code=status.HTTP_403_FORBIDDEN,
        #         detail=f"Required roles: {self.allowed_roles}"
        #     )
        # return True
        pass

# USAGE in FastAPI:
"""
from fastapi import APIRouter, Depends

router = APIRouter()

# Only admins can access this
@router.get(
    "/users",
    dependencies=[Depends(RBACDependency(["admin"]))]
)
async def list_users():
    return {"users": [...]}

# Admins OR SalesManagers can access
@router.get(
    "/leads",
    dependencies=[Depends(RBACDependency(["admin", "sales_manager"]))]
)
async def list_leads():
    return {"leads": [...]}
"""

# ============================================
# PART 4: Row-Level Security (RLS)
# ============================================

"""
PROBLEM: Sales Person A shouldn't see Sales Person B's leads.

SOLUTION: Row-Level Security (filter data by ownership)

APPROACHES:

1. Application-Level (we're using this)
   - Filter in repository: find({"assigned_to": current_user.id})
   - ✅ Portable (works with any DB)
   - ❌ Easy to forget (security bug!)

2. Database-Level (Postgres RLS)
   - CREATE POLICY: Filter at DB level
   - ✅ Foolproof (can't bypass)
   - ❌ MongoDB doesn't support natively

3. Middleware-Level (Proxy)
   - Hasura, PostgREST add RLS automatically
   - ✅ No code needed
   - ❌ Vendor lock-in
"""

class RowLevelSecurityMixin:
    """
    Mixin for repositories that enforce RLS.
    
    PATTERN: Template Method Pattern
    - Base class defines algorithm
    - Subclass implements specifics
    
    INTERVIEW TIP: Explain GoF patterns (Factory, Template Method, etc.)
    """
    
    def apply_rls_filter(self, base_filter: dict, current_user) -> dict:
        """
        Apply row-level security to MongoDB filter.
        
        PSEUDOCODE:
        1. If user is admin: return base_filter (no restriction)
        2. If user is sales_person: add {"assigned_to": user.id}
        3. If user is sales_manager: add {"team_id": user.team_id}
        
        USAGE:
        leads = await collection.find(
            self.apply_rls_filter({}, current_user)
        )
        """
        # if current_user.role == UserRole.ADMIN:
        #     return base_filter
        # elif current_user.role == UserRole.SALES_PERSON:
        #     return {**base_filter, "assigned_to": current_user.id}
        # elif current_user.role == UserRole.SALES_MANAGER:
        #     return {**base_filter, "team_id": current_user.team_id}
        pass

# ============================================
# PART 5: Testing RBAC
# ============================================

"""
CRITICAL: Security bugs in RBAC = data breaches!

TEST CASES:
1. Positive: Authorized user can access
2. Negative: Unauthorized user gets 403
3. Edge: No token = 401
4. Edge: Expired token = 401
5. Edge: Tampered token = 401
"""

# Example test (pytest):
"""
async def test_admin_can_list_all_users(client, admin_token):
    response = await client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200

async def test_sales_person_cannot_list_users(client, sales_token):
    response = await client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {sales_token}"}
    )
    assert response.status_code == 403
    assert "Required roles" in response.json()["detail"]
"""

# ============================================
# PART 6: Real Interview Question
# ============================================

"""
Q: "Design a permission system where a user can have multiple roles, 
    and roles can have hierarchical inheritance."

ANSWER (staff-level):

1. Data Model:
   users: {_id, role_ids: ["role1", "role2"]}
   roles: {_id, name, parent_role_id, permissions: []}

2. Algorithm (Get Effective Permissions):
   def get_permissions(user_id):
       roles = get_user_roles(user_id)
       permissions = set()
       
       for role in roles:
           permissions.update(role.permissions)
           # Recursively get parent permissions
           parent = role.parent_role_id
           while parent:
               permissions.update(parent.permissions)
               parent = parent.parent_role_id
       
       return permissions

3. Caching Strategy:
   - Cache effective permissions in Redis
   - TTL: 15 minutes
   - Invalidate on role change
   
   TIME COMPLEXITY:
   - Without cache: O(n * h) where n=roles, h=hierarchy depth
   - With cache: O(1)

4. Scale Considerations:
   - For 1M users: Precompute permissions (materialized view)
   - For real-time: Use Redis pub/sub to invalidate cache
"""

# ============================================
# RECOMMENDED READING
# ============================================

"""
1. NIST RBAC Model: https://csrc.nist.gov/projects/role-based-access-control
   - The academic standard

2. AWS IAM Best Practices: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
   - How Amazon does it at scale

3. Google Zanzibar Paper: https://research.google/pubs/pub48190/
   - How Google does ABAC for billions of users

4. OWASP Authorization Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
   - Security best practices

5. Casbin Documentation: https://casbin.org/docs/overview
   - Open-source policy engine
"""

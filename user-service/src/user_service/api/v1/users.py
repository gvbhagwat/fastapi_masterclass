"""
User API Endpoints (FastAPI)

This is the "Controller" in MVC pattern.

RESPONSIBILITIES:
- HTTP request/response handling
- Input validation (Pydantic does this!)
- Call service layer
- Return appropriate status codes

NOT RESPONSIBLE FOR:
- Business logic (Service layer)
- Data access (Repository layer)
- Complex validation (should be in Service)
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from typing import List
from ..models import User, UserCreate, UserResponse, UserLogin, TokenResponse
from ..services.user_service import UserService
from ..dependencies import get_user_service
from ..rbac import get_current_user, admin_only, RequireOwnership

router = APIRouter(prefix="/users", tags=["users"])

# ============================================
# Public Endpoints (No Auth Required)
# ============================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account. Email must be unique."
)
async def register(
    user_create: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """
    Register a new user.
    
    PSEUDOCODE:
    1. Pydantic validates UserCreate (email format, password length)
    2. Call service.register()
    3. Return UserResponse (no password!)
    
    STATUS CODES:
    - 201: Created successfully
    - 400: Validation error (Pydantic)
    - 409: Email already exists (DuplicateKeyError)
    
    INTERVIEW TIP:
    "Why 201 instead of 200?"
    ANSWER: "201 Created is semantically correct for POST that creates a resource."
    """
    # TODO:
    # try:
    #     user = await user_service.register(user_create)
    #     return UserResponse(**user.model_dump())
    # except ValueError as e:
    #     raise HTTPException(status_code=409, detail=str(e))
    pass

@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login",
    description="Authenticate and get JWT access token"
)
async def login(
    credentials: UserLogin,
    request: Request,
    user_service: UserService = Depends(get_user_service)
):
    """
    Authenticate user and return JWT token.
    
    PSEUDOCODE:
    1. Extract IP from request (for audit log)
    2. Call service.login()
    3. Return JWT token
    
    SECURITY:
    - Rate limiting (SlowAPI): Max 5 attempts per minute per IP
    - Audit logging: Log all login attempts (success + failure)
    - Generic error: Don't leak "user not found" vs "wrong password"
    
    STATUS CODES:
    - 200: Login successful
    - 401: Invalid credentials
    - 429: Too many requests (rate limited)
    
    RESPONSE HEADERS:
    - X-Request-ID: For correlation (debugging)
    """
    # TODO:
    # try:
    #     ip_address = request.client.host
    #     token = await user_service.login(credentials, ip_address)
    #     return token
    # except ValueError:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Invalid credentials",
    #         headers={"WWW-Authenticate": "Bearer"}
    #     )
    pass

# ============================================
# Protected Endpoints (Auth Required)
# ============================================

@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get the authenticated user's profile"
)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current user's profile.
    
    PSEUDOCODE:
    1. FastAPI calls get_current_user() (validates JWT)
    2. Return current_user
    
    NO database query needed!
    - get_current_user already fetched user from DB
    - Cached in request scope
    
    TIME COMPLEXITY: O(1) - No DB call!
    
    OPTIMIZATION:
    - Cache user in Redis (15min TTL)
    - Key: "user:{token_hash}"
    - Reduces DB load for frequent requests
    """
    # TODO:
    # return UserResponse(**current_user.model_dump())
    pass

@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user profile"
)
async def update_me(
    update_data: dict,  # Or create UpdateUser DTO
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Update current user's profile.
    
    PSEUDOCODE:
    1. Get current user from JWT
    2. Call service.update_user()
    3. Return updated user
    
    ALLOWED FIELDS:
    - full_name
    - (other non-sensitive fields)
    
    NOT ALLOWED:
    - role (only admin can change)
    - hashed_password (separate endpoint)
    """
    # TODO:
    # updated_user = await user_service.update_user(current_user.id, update_data)
    # return UserResponse(**updated_user.model_dump())
    pass

# ============================================
# Admin Endpoints (RBAC: Admin Only)
# ============================================

@router.get(
    "",
    response_model=List[UserResponse],
    dependencies=[Depends(admin_only)],
    summary="List all users (Admin only)"
)
async def list_users(
    skip: int = 0,
    limit: int = 100,
    user_service: UserService = Depends(get_user_service)
):
    """
    List all users with pagination.
    
    RBAC: Only admins can access
    - dependencies=[Depends(admin_only)] enforces this
    - Returns 403 if user.role != "admin"
    
    PAGINATION:
    - skip: Offset (default 0)
    - limit: Page size (max 100)
    
    RESPONSE:
    - Array of UserResponse (no passwords!)
    - Headers: X-Total-Count (for frontend pagination)
    
    OPTIMIZATION:
    - Add filters: ?role=sales_person&is_active=true
    - Add sorting: ?sort=-created_at
    - Use cursor-based pagination for large datasets
    """
    # TODO:
    # users = await user_service.list_users(skip, limit)
    # return [UserResponse(**u.model_dump()) for u in users]
    pass

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(admin_only)],
    summary="Get user by ID (Admin only)"
)
async def get_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service)
):
    """
    Get any user by ID (admin only).
    
    PATH PARAMETERS:
    - user_id: UUIDv7 string
    
    STATUS CODES:
    - 200: User found
    - 404: User not found
    - 403: Not authorized (not admin)
    """
    # TODO:
    # user = await user_service.get_user_by_id(user_id)
    # if not user:
    #     raise HTTPException(status_code=404, detail="User not found")
    # return UserResponse(**user.model_dump())
    pass

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(admin_only)],
    summary="Delete user (Admin only)"
)
async def delete_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service)
):
    """
    Delete user (soft delete in production).
    
    STATUS CODES:
    - 204: Deleted successfully (No Content)
    - 404: User not found
    
    WHY 204 instead of 200?
    - 204 = Success, no response body
    - Semantically correct for DELETE
    
    RESPONSE:
    - None (204 has no body)
    """
    # TODO:
    # success = await user_service.delete_user(user_id)
    # if not success:
    #     raise HTTPException(status_code=404, detail="User not found")
    # return None  # 204 No Content
    pass

# ============================================
# Error Handling
# ============================================

"""
Global error handlers are defined in main.py:

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(status_code=400, content={"detail": str(exc)})

@app.exception_handler(DuplicateKeyError)
async def duplicate_key_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": "Resource already exists"})
"""

# ============================================
# OpenAPI Documentation
# ============================================

"""
FastAPI automatically generates OpenAPI docs.

View at:
- http://localhost:8001/docs (Swagger UI)
- http://localhost:8001/redoc (ReDoc)

Customization:
@router.post(
    "/register",
    responses={
        201: {"description": "User created successfully"},
        409: {"description": "Email already exists"}
    },
    response_description="The created user"
)
"""

"""
Main FastAPI application for User Service.

This is the entry point for the application.
It wires together:
- Database connections
- API routers
- Middleware
- Lifecycle events

ARCHITECTURE:
    Client -> FastAPI -> Router -> Dependency -> Service -> Repository -> MongoDB
    
INTERVIEW TIP: Always separate concerns. Don't put business logic in routes.
"""

from fastapi import FastAPI, HTTPException, Depends, status, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
import phonenumbers
from phonenumbers import NumberParseException
from datetime import datetime
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
import logging

from .config import settings
from .models import UserRegister, UserLogin, UserResponse, Token, UserRole
from .auth import get_password_hash, verify_password, create_access_token, create_refresh_token
from .database import connect_to_mongo, close_mongo_connection, get_database

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# APPLICATION SETUP
# ============================================================================

app = FastAPI(
    title="User Service - Chapter 1",
    description="Production-ready authentication service with JWT and RBAC",
    version="1.0.0",
    docs_url="/api/docs",  # Swagger UI
    redoc_url="/api/redoc"  # ReDoc
)

# CORS Middleware
# WHY: Allows frontend (React/Vue) to call our API from different origin
# SECURITY: In production, replace "*" with specific domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Replace with actual frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# LIFECYCLE EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Run on application startup.
    
    - Connects to MongoDB
    - Creates indexes
    - Initializes any caches
    
    INTERVIEW TIP: Always handle startup/shutdown gracefully.
    """
    logger.info("Starting User Service...")
    await connect_to_mongo()
    logger.info("User Service started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Run on application shutdown.
    
    - Closes database connections
    - Flushes any pending writes
    
    WHY: Prevents connection leaks and data loss.
    """
    logger.info("Shutting down User Service...")
    await close_mongo_connection()
    logger.info("User Service shut down successfully")


# ============================================================================
# DEPENDENCIES
# ============================================================================

# OAuth2 scheme for JWT
# This tells FastAPI where to find the token (Authorization header)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncIOMotorDatabase = Depends(get_database)
) -> dict:
    """
    Dependency to get current authenticated user.
    
    Validates JWT token and fetches user from database.
    
    Args:
        token: JWT access token from Authorization header
        db: Database instance
        
    Returns:
        dict: User document from MongoDB
        
    Raises:
        HTTPException: 401 if token invalid or user not found
        
    Time Complexity: O(log n) - MongoDB indexed lookup
    
    INTERVIEW TIP: This is called on EVERY protected endpoint.
    Keep it fast (use indexes, consider caching).
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode JWT
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            raise credentials_exception
            
    except JWTError as e:
        logger.warning(f"JWT decode error: {e}")
        raise credentials_exception
    
    # Fetch user from database
    # WHY ObjectId: MongoDB uses ObjectId for _id field
    try:
        user = await db.users.find_one({"_id": ObjectId(user_id)})
    except Exception as e:
        logger.error(f"Database error: {e}")
        raise credentials_exception
    
    if user is None:
        raise credentials_exception
        
    return user


# ============================================================================
# ROUTERS
# ============================================================================

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
users_router = APIRouter(prefix="/api/v1/users", tags=["Users"])


# ============================================================================
# AUTH ENDPOINTS
# ============================================================================

@auth_router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user: UserRegister,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Register a new user.
    
    Flow:
        1. Validate phone number (E.164 format)
        2. Check uniqueness (phone + email)
        3. Hash password (bcrypt)
        4. Store in MongoDB
        
    Security:
        - Password never stored in plain text
        - Phone normalized to prevent duplicates
        
    Time Complexity: O(log n) - Two indexed lookups + one insert
    
    Args:
        user: Registration data (phone, password, name, email, role)
        db: Database instance (injected)
        
    Returns:
        UserResponse: Created user (without password)
        
    Raises:
        HTTPException: 400 if phone/email already exists
    """
    logger.info(f"Registration attempt for phone: {user.phone}")
    
    # 1. Check if phone already exists
    # WHY: Phone is our primary identifier
    if await db.users.find_one({"phone": user.phone}):
        logger.warning(f"Phone already registered: {user.phone}")
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # 2. Check if email already exists (if provided)
    if user.email and await db.users.find_one({"email": user.email}):
        logger.warning(f"Email already registered: {user.email}")
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 3. Create user document
    now = datetime.utcnow()
    user_doc = {
        "phone": user.phone,  # Already normalized to E.164 by Pydantic validator
        "email": user.email,
        "hashed_password": get_password_hash(user.password),
        "full_name": user.full_name,
        "role": user.role,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
        "last_login": None
    }
    
    # 4. Insert into MongoDB
    result = await db.users.insert_one(user_doc)
    logger.info(f"User registered successfully: {result.inserted_id}")
    
    # Return user (without password)
    return {
        "id": str(result.inserted_id),
        **user_doc
    }


@auth_router.post("/login", response_model=Token)
async def login(
    creds: UserLogin,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Authenticate user and return JWT tokens.
    
    Flow:
        1. Normalize identifier (phone or email)
        2. Find user in database
        3. Verify password (bcrypt)
        4. Update last_login timestamp
        5. Generate access + refresh tokens
        
    Security:
        - Constant-time password comparison (bcrypt)
        - Generic error message (don't leak if user exists)
        - Audit trail (last_login)
        
    Time Complexity: O(log n) - Indexed lookup + bcrypt verify (~100ms)
    
    Args:
        creds: Login credentials (phone/email + password)
        db: Database instance (injected)
        
    Returns:
        Token: Access token (30min) + Refresh token (7 days)
        
    Raises:
        HTTPException: 401 if credentials invalid
    """
    logger.info(f"Login attempt for: {creds.identifier}")
    
    # 1. Normalize identifier (phone or email)
    identifier = creds.identifier
    try:
        # Try to parse as phone number
        parsed = phonenumbers.parse(identifier, None)
        if phonenumbers.is_valid_number(parsed):
            identifier = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            logger.debug(f"Normalized phone: {identifier}")
    except NumberParseException:
        # Not a phone number, assume email
        pass
    
    # 2. Find user by phone OR email
    # WHY $or: Allows login with either identifier
    user = await db.users.find_one({
        "$or": [{"phone": identifier}, {"email": identifier}]
    })
    
    # 3. Verify password
    # SECURITY: Use generic error message (don't leak if user exists)
    if not user or not verify_password(creds.password, user["hashed_password"]):
        logger.warning(f"Failed login attempt for: {creds.identifier}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone/email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 4. Update last_login (audit trail)
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    
    # 5. Generate tokens
    user_id = str(user["_id"])
    access_token = create_access_token(data={"sub": user_id, "role": user["role"]})
    refresh_token = create_refresh_token(data={"sub": user_id})
    
    logger.info(f"User logged in successfully: {user_id}")
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# ============================================================================
# USER ENDPOINTS
# ============================================================================

@users_router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: dict = Depends(get_current_user)):
    """
    Get current user's profile.
    
    This endpoint demonstrates:
        - Dependency injection (get_current_user)
        - JWT-based authentication
        - Response model validation
        
    The user ID comes from the JWT token, NOT the URL.
    WHY: Security. Users can only see their own profile.
    
    Args:
        current_user: Injected by get_current_user dependency
        
    Returns:
        UserResponse: User profile (without password)
    """
    # Convert ObjectId to string for JSON serialization
    current_user["id"] = str(current_user["_id"])
    return current_user


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Health check endpoint for load balancers / Kubernetes.
    
    Returns 200 if service is running.
    In production, you'd also check:
        - Database connectivity
        - External service availability
    """
    return {"status": "healthy", "service": "user-service"}


# ============================================================================
# REGISTER ROUTERS
# ============================================================================

app.include_router(auth_router)
app.include_router(users_router)

"""
FastAPI Application Entry Point

This is where everything comes together.

INTERVIEW QUESTION:
"Walk me through the request lifecycle in your FastAPI app."
ANSWER: Show this file + explain middleware → exception handlers → routes → dependencies
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from prometheus_client import make_asgi_app

from .config import settings
from .database import db
from .api.v1.users import router as users_router

# ============================================
# Lifespan Events (Startup/Shutdown)
# ============================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager (new in FastAPI 0.93+).
    
    WHY lifespan instead of @app.on_event("startup")?
    - More explicit (context manager pattern)
    - Ensures cleanup even if startup fails
    - Recommended by FastAPI docs
    
    STARTUP SEQUENCE:
    1. Connect to MongoDB
    2. Create indexes
    3. Verify connections
    
    SHUTDOWN SEQUENCE:
    1. Close MongoDB connection
    2. Close Redis connection (if any)
    """
    # STARTUP
    print("🚀 Starting User Service...")
    
    # TODO:
    # 1. Connect to MongoDB
    # await db.connect()
    #
    # 2. Create indexes
    # database = db.get_db()
    # await create_indexes(database)
    #
    # 3. Verify health
    # print("✅ MongoDB connected")
    # print(f"✅ User Service running on :{settings.PORT}")
    
    yield  # Application runs here
    
    # SHUTDOWN
    print("🛑 Shutting down User Service...")
    # TODO:
    # await db.close()
    print("✅ Connections closed")

async def create_indexes(db):
    """
    Create MongoDB indexes on startup.
    
    WHY on startup?
    - Fail-fast: If index creation fails, app won't start
    - No manual migration needed
    
    PRODUCTION:
    - Run migrations separately (Alembic equivalent for Mongo)
    - Use create_index with background=True (don't block startup)
    """
    # TODO:
    # # User indexes
    # await db.users.create_index("email", unique=True)
    # await db.users.create_index([("role", 1), ("is_active", 1)])
    #
    # # Event indexes
    # await db.user_events.create_index([("user_id", 1), ("created_at", -1)])
    # await db.user_events.create_index([("event_type", 1), ("created_at", -1)])
    # await db.user_events.create_index("created_at", expireAfterSeconds=2592000)
    pass

# ============================================
# FastAPI App Configuration
# ============================================

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="User Service with JWT Auth, RBAC, and MongoDB",
    # WHY docs_url="/api/v1/docs"?
    # - Versioned docs (matches API versioning)
    # - Can disable in production (docs_url=None)
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    lifespan=lifespan
)

# ============================================
# CORS Middleware
# ============================================

app.add_middleware(
    CORSMiddleware,
    # PRODUCTION: Whitelist only your frontend domain
    # allow_origins=["https://yourdomain.com"],
    allow_origins=["*"] if settings.DEBUG else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

"""
WHY CORS?
- Browsers block cross-origin requests by default
- Frontend (localhost:3000) → API (localhost:8001) = cross-origin!

SECURITY:
- allow_origins=["*"] is DANGEROUS in production
- Attacker can call your API from malicious website
- Always whitelist specific domains

INTERVIEW TIP:
"What's the Same-Origin Policy and why do we need CORS?"
ANSWER: SOP prevents JavaScript from accessing cross-origin resources. CORS is a secure way to allow specific cross-origin requests.
"""

# ============================================
# Routers
# ============================================

app.include_router(users_router, prefix="/api/v1")

"""
URL STRUCTURE:
POST /api/v1/users/register
POST /api/v1/users/login
GET  /api/v1/users/me
GET  /api/v1/users (admin only)

WHY /api/v1?
- API versioning (can release /api/v2 without breaking clients)
- Clear separation (/ can serve frontend, /api serves backend)

ALTERNATIVE: Header versioning
- Accept: application/vnd.myapi.v1+json
- More RESTful but harder for clients
"""

# ============================================
# Prometheus Metrics
# ============================================

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

"""
Prometheus scrapes /metrics endpoint every 15s.

Metrics exposed:
- http_requests_total (counter)
- http_request_duration_seconds (histogram)
- mongodb_queries_total (counter)

View at: http://localhost:8001/metrics

PRODUCTION:
- Protect /metrics with basic auth
- Or use internal IP whitelisting
- Don't expose publicly (info leak!)
"""

# ============================================
# Health Check
# ============================================

@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint.
    
    KUBERNETES:
    - Liveness probe: Is app running? (GET /health)
    - Readiness probe: Can app serve traffic? (GET /ready)
    
    RESPONSE:
    - 200: Healthy
    - 503: Unhealthy (MongoDB down, etc.)
    
    PRODUCTION:
    - Check MongoDB connection
    - Check Redis connection
    - Return detailed status
    """
    # TODO:
    # try:
    #     await db.get_db().command('ping')
    #     return {"status": "healthy", "mongodb": "connected"}
    # except Exception as e:
    #     return JSONResponse(
    #         status_code=503,
    #         content={"status": "unhealthy", "error": str(e)}
    #     )
    return {"status": "healthy"}

# ============================================
# Global Exception Handlers
# ============================================

from fastapi.responses import JSONResponse
from fastapi import Request

@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """
    Handle ValueError (business logic errors).
    
    EXAMPLES:
    - "Email already exists"
    - "Invalid credentials"
    
    STATUS CODE: 400 Bad Request
    """
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )

"""
WHY global exception handlers?
- DRY: Don't repeat try/except in every route
- Consistency: Same error format across API
- Logging: Centralized error logging

ERROR RESPONSE FORMAT (RFC 7807):
{
    "type": "https://api.example.com/errors/invalid-credentials",
    "title": "Invalid Credentials",
    "status": 401,
    "detail": "The provided email or password is incorrect",
    "instance": "/api/v1/users/login"
}
"""

# ============================================
# Request ID Middleware
# ============================================

import uuid
from starlette.middleware.base import BaseHTTPMiddleware

class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Add X-Request-ID to every request/response.
    
    WHY?
    - Distributed tracing (correlate logs across services)
    - Debugging (show user this ID in error messages)
    - Monitoring (track request through system)
    
    IMPLEMENTATION:
    1. Check if client sent X-Request-ID
    2. If not, generate new UUID
    3. Add to response headers
    4. Add to structured logs
    """
    async def dispatch(self, request, call_next):
        # TODO:
        # request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        # # Store in context for logging
        # # structlog.contextvars.bind_contextvars(request_id=request_id)
        # response = await call_next(request)
        # response.headers["X-Request-ID"] = request_id
        # return response
        return await call_next(request)

app.add_middleware(RequestIDMiddleware)

# ============================================
# Running the App
# ============================================

"""
DEVELOPMENT:
uvicorn user_service.main:app --reload --port 8001

PRODUCTION:
uvicorn user_service.main:app --host 0.0.0.0 --port 8001 --workers 4

WHY 4 workers?
- CPU cores: Use (cores * 2) + 1
- Example: 2 cores → 5 workers

GUNICORN (alternative):
gunicorn user_service.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "user_service.main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG
    )

"""
Test suite for User Service.

Tests cover:
- Registration (happy path + edge cases)
- Login (phone, email, invalid credentials)
- Protected endpoints (/me)
- JWT token validation

Run with: pytest -v
Coverage: pytest --cov=app --cov-report=html
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import connect_to_mongo, close_mongo_connection, get_database
from app.config import settings
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_test_db():
    """
    Setup test database before all tests.
    Cleanup after all tests complete.
    """
    # Use separate test database
    settings.DB_NAME = "test_user_service"
    
    await connect_to_mongo()
    yield
    
    # Cleanup: Drop test database
    db = get_database()
    client = db.client
    await client.drop_database(settings.DB_NAME)
    await close_mongo_connection()


@pytest.fixture(autouse=True)
async def clean_db():
    """Clean database before each test."""
    db = get_database()
    await db.users.delete_many({})


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


# ============================================================================
# REGISTRATION TESTS
# ============================================================================

def test_register_success(client):
    """Test successful user registration."""
    response = client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "securepassword123",
        "full_name": "Test User",
        "email": "test@example.com",
        "role": "sales_person"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["phone"] == "+14155552671"
    assert data["email"] == "test@example.com"
    assert "hashed_password" not in data  # Password should not be returned
    assert "id" in data


def test_register_duplicate_phone(client):
    """Test registration with duplicate phone number."""
    # Register first user
    client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "password123",
        "full_name": "User One"
    })
    
    # Try to register with same phone
    response = client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "password456",
        "full_name": "User Two"
    })
    
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_register_invalid_phone(client):
    """Test registration with invalid phone number."""
    response = client.post("/api/v1/auth/register", json={
        "phone": "123",  # Invalid
        "password": "password123",
        "full_name": "Test User"
    })
    
    assert response.status_code == 422  # Validation error


# ============================================================================
# LOGIN TESTS
# ============================================================================

def test_login_with_phone_success(client):
    """Test successful login with phone number."""
    # Register user
    client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "securepassword123",
        "full_name": "Test User"
    })
    
    # Login
    response = client.post("/api/v1/auth/login", json={
        "identifier": "+14155552671",
        "password": "securepassword123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_with_email_success(client):
    """Test successful login with email."""
    # Register user
    client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "securepassword123",
        "full_name": "Test User",
        "email": "test@example.com"
    })
    
    # Login with email
    response = client.post("/api/v1/auth/login", json={
        "identifier": "test@example.com",
        "password": "securepassword123"
    })
    
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    """Test login with incorrect password."""
    # Register user
    client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "correctpassword",
        "full_name": "Test User"
    })
    
    # Login with wrong password
    response = client.post("/api/v1/auth/login", json={
        "identifier": "+14155552671",
        "password": "wrongpassword"
    })
    
    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()


def test_login_nonexistent_user(client):
    """Test login with non-existent user."""
    response = client.post("/api/v1/auth/login", json={
        "identifier": "+14155559999",
        "password": "anypassword"
    })
    
    assert response.status_code == 401


# ============================================================================
# PROTECTED ENDPOINT TESTS
# ============================================================================

def test_get_me_success(client):
    """Test /me endpoint with valid token."""
    # Register and login
    client.post("/api/v1/auth/register", json={
        "phone": "+14155552671",
        "password": "password123",
        "full_name": "Test User",
        "email": "test@example.com"
    })
    
    login_response = client.post("/api/v1/auth/login", json={
        "identifier": "+14155552671",
        "password": "password123"
    })
    token = login_response.json()["access_token"]
    
    # Call /me
    response = client.get("/api/v1/users/me", headers={
        "Authorization": f"Bearer {token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["phone"] == "+14155552671"
    assert data["email"] == "test@example.com"


def test_get_me_no_token(client):
    """Test /me endpoint without token."""
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401


def test_get_me_invalid_token(client):
    """Test /me endpoint with invalid token."""
    response = client.get("/api/v1/users/me", headers={
        "Authorization": "Bearer invalid_token_here"
    })
    assert response.status_code == 401


# ============================================================================
# HEALTH CHECK TEST
# ============================================================================

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

"""
Pytest Configuration and Fixtures

WHY fixtures?
- Reusable test setup (DRY principle)
- Automatic cleanup (teardown)
- Dependency injection for tests

INTERVIEW QUESTION:
"How do you test async code in Python?"
ANSWER: "pytest-asyncio with async fixtures and test functions."
"""

import pytest
import asyncio
from mongomock_motor import AsyncMongoMockClient
from fastapi.testclient import TestClient
from user_service.main import app
from user_service.database import get_database
from user_service.dependencies import get_user_service, get_user_repository, get_event_repository

# ============================================
# Event Loop Fixture
# ============================================

@pytest.fixture(scope="session")
def event_loop():
    """
    Create event loop for async tests.
    
    WHY scope="session"?
    - Reuse same event loop for all tests (faster)
    - Alternative: scope="function" (new loop per test, slower but isolated)
    
    TRADEOFF:
    - Session: Fast but tests may interfere
    - Function: Slow but completely isolated
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

# ============================================
# Mock Database Fixture
# ============================================

@pytest.fixture
async def mock_db():
    """
    Mock MongoDB for testing.
    
    WHY mongomock_motor?
    - In-memory MongoDB (no Docker needed!)
    - Fast (milliseconds vs seconds)
    - Isolated (each test gets fresh DB)
    
    ALTERNATIVES:
    - testcontainers: Real MongoDB in Docker (slower but more accurate)
    - pytest-mongodb: Fixture for real MongoDB
    
    TRADEOFF:
    - mongomock: Fast, missing some MongoDB features (aggregation pipeline)
    - Real MongoDB: Slow, 100% feature parity
    
    DECISION: mongomock for unit tests, real MongoDB for integration tests
    """
    # TODO:
    # client = AsyncMongoMockClient()
    # db = client.test_db
    # yield db
    # await client.close()
    pass

# ============================================
# Override Dependencies
# ============================================

@pytest.fixture
def client(mock_db):
    """
    TestClient with mocked dependencies.
    
    PSEUDOCODE:
    1. Create TestClient
    2. Override get_database dependency
    3. All DB queries go to mock
    
    WHY dependency override?
    - No need to mock every repository/service
    - FastAPI resolves mocks automatically
    - cleaner test code
    
    USAGE:
    def test_register(client):
        response = client.post("/api/v1/users/register", json={...})
        assert response.status_code == 201
    """
    # TODO:
    # # Override database dependency
    # app.dependency_overrides[get_database] = lambda: mock_db
    #
    # # Create test client
    # with TestClient(app) as test_client:
    #     yield test_client
    #
    # # Cleanup
    # app.dependency_overrides.clear()
    pass

# ============================================
# Common Test Data Fixtures
# ============================================

@pytest.fixture
def sample_user_create():
    """Sample user data for registration tests."""
    # TODO:
    # from user_service.models import UserCreate
    # return UserCreate(
    #     email="test@example.com",
    #     password="SecurePass123!",
    #     full_name="Test User"
    # )
    pass

@pytest.fixture
def sample_admin_user():
    """Sample admin user for RBAC tests."""
    # TODO:
    # from user_service.models import User, UserRole
    # return User(
    #     email="admin@example.com",
    #     hashed_password="...",
    #     role=UserRole.ADMIN,
    #     is_active=True
    # )
    pass

# ============================================
# JWT Token Fixture
# ============================================

@pytest.fixture
def admin_token():
    """
    Generate JWT token for admin user.
    
    WHY?
    - Test protected endpoints
    - Test RBAC (admin-only routes)
    
    USAGE:
    def test_list_users(client, admin_token):
        response = client.get(
            "/api/v1/users",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
    """
    # TODO:
    # from user_service.auth import create_access_token
    # token_data = {"user_id": "admin-123", "role": "admin"}
    # return create_access_token(token_data)
    pass

# ============================================
# Pytest Configuration
# ============================================

def pytest_configure(config):
    """
    Configure pytest.
    
    MARKERS:
    - @pytest.mark.slow: Skip slow tests in CI
    - @pytest.mark.integration: Real MongoDB required
    - @pytest.mark.unit: Fast unit tests
    
    USAGE:
    pytest -m "not slow"  # Skip slow tests
    pytest -m unit        # Run only unit tests
    """
    config.addinivalue_line("markers", "slow: marks tests as slow")
    config.addinivalue_line("markers", "integration: integration tests")
    config.addinivalue_line("markers", "unit: unit tests")

# ============================================
# Testing Best Practices
# ============================================

"""
TEST PYRAMID:
    /\
   /E2E\     ← Few (10%) - Full system, browser tests
  /------\
 /  INT   \  ← Some (30%) - API tests, DB tests
/----------\
/   UNIT    \ ← Many (60%) - Functions, classes

AAA PATTERN (Arrange-Act-Assert):

def test_register_user():
    # ARRANGE: Setup test data
    user_data = {"email": "test@example.com", "password": "pass123"}
    
    # ACT: Execute the code
    response = client.post("/api/v1/users/register", json=user_data)
    
    # ASSERT: Verify results
    assert response.status_code == 201
    assert response.json()["email"] == user_data["email"]

NAMING CONVENTION:
- test_<function>_<scenario>_<expected_result>
- Example: test_register_duplicate_email_returns_409
"""

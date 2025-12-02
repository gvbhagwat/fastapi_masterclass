"""
Test Suite for User API

STRATEGY:
- Unit tests: Repositories, Services (mock DB)
- Integration tests: API endpoints (mock DB)
- E2E tests: Full flow (real DB, testcontainers)

COVERAGE TARGET: 60%+ (industry standard for services)
"""

import pytest
from fastapi import status

# ============================================
# Registration Tests
# ============================================

@pytest.mark.asyncio
async def test_register_success(client, sample_user_create):
    """
    Test successful user registration.
    
    SCENARIO: Valid user data
    EXPECTED: 201 Created, user returned (no password)
    
    AAA PATTERN:
    - Arrange: sample_user_create fixture
    - Act: POST /api/v1/users/register
    - Assert: status 201, email matches, no password in response
    """
    # TODO:
    # # Act
    # response = client.post(
    #     "/api/v1/users/register",
    #     json=sample_user_create.model_dump()
    # )
    #
    # # Assert
    # assert response.status_code == status.HTTP_201_CREATED
    # data = response.json()
    # assert data["email"] == sample_user_create.email
    # assert "hashed_password" not in data  # Security check!
    # assert "password" not in data
    # assert "id" in data
    pass

@pytest.mark.asyncio
async def test_register_duplicate_email_returns_409(client, sample_user_create):
    """
    Test duplicate email rejection.
    
    SCENARIO: Register same email twice
    EXPECTED: Second attempt returns 409 Conflict
    
    INTERVIEW INSIGHT:
    "How do you test error cases?"
    ANSWER: "Test both happy path AND error paths. Error cases often reveal edge case bugs."
    """
    # TODO:
    # # Arrange: Register once
    # client.post("/api/v1/users/register", json=sample_user_create.model_dump())
    #
    # # Act: Register again (same email)
    # response = client.post("/api/v1/users/register", json=sample_user_create.model_dump())
    #
    # # Assert
    # assert response.status_code == status.HTTP_409_CONFLICT
    # assert "already exists" in response.json()["detail"].lower()
    pass

@pytest.mark.asyncio
async def test_register_invalid_email_returns_422(client):
    """
    Test Pydantic validation.
    
    SCENARIO: Invalid email format
    EXPECTED: 422 Unprocessable Entity (Pydantic error)
    
    WHY 422, not 400?
    - 422: Validation error (semantically invalid)
    - 400: Malformed request (syntactically invalid)
    """
    # TODO:
    # response = client.post(
    #     "/api/v1/users/register",
    #     json={"email": "not-an-email", "password": "pass123"}
    # )
    # assert response.status_code == 422
    pass

# ============================================
# Login Tests
# ============================================

@pytest.mark.asyncio
async def test_login_success_returns_token(client, sample_user_create):
    """
    Test successful login.
    
    SCENARIO: Register → Login
    EXPECTED: 200 OK, JWT token returned
    """
    # TODO:
    # # Arrange: Register user
    # client.post("/api/v1/users/register", json=sample_user_create.model_dump())
    #
    # # Act: Login
    # response = client.post(
    #     "/api/v1/users/login",
    #     json={
    #         "email": sample_user_create.email,
    #         "password": sample_user_create.password
    #     }
    # )
    #
    # # Assert
    # assert response.status_code == 200
    # data = response.json()
    # assert "access_token" in data
    # assert data["token_type"] == "bearer"
    pass

@pytest.mark.asyncio
async def test_login_wrong_password_returns_401(client, sample_user_create):
    """
    Test login with wrong password.
    
    SCENARIO: Valid email, wrong password
    EXPECTED: 401 Unauthorized
    
    SECURITY: Error message should NOT reveal "user exists but wrong password"
    """
    # TODO:
    # # Arrange
    # client.post("/api/v1/users/register", json=sample_user_create.model_dump())
    #
    # # Act
    # response = client.post(
    #     "/api/v1/users/login",
    #     json={"email": sample_user_create.email, "password": "WrongPass123"}
    # )
    #
    # # Assert
    # assert response.status_code == 401
    # assert response.json()["detail"] == "Invalid credentials"  # Generic message!
    pass

@pytest.mark.asyncio
async def test_login_nonexistent_user_returns_401(client):
    """
    Test login with nonexistent email.
    
    SECURITY: Same error as wrong password (don't leak user existence!)
    """
    # TODO:
    # response = client.post(
    #     "/api/v1/users/login",
    #     json={"email": "nobody@example.com", "password": "pass123"}
    # )
    # assert response.status_code == 401
    # assert response.json()["detail"] == "Invalid credentials"
    pass

# ============================================
# Protected Endpoint Tests
# ============================================

@pytest.mark.asyncio
async def test_get_me_success(client, admin_token):
    """
    Test /users/me endpoint.
    
    SCENARIO: Valid JWT token
    EXPECTED: 200 OK, user profile
    """
    # TODO:
    # response = client.get(
    #     "/api/v1/users/me",
    #     headers={"Authorization": f"Bearer {admin_token}"}
    # )
    # assert response.status_code == 200
    # assert "email" in response.json()
    pass

@pytest.mark.asyncio
async def test_get_me_no_token_returns_401(client):
    """
    Test /users/me without token.
    
    SCENARIO: No Authorization header
    EXPECTED: 401 Unauthorized
    """
    # TODO:
    # response = client.get("/api/v1/users/me")
    # assert response.status_code == 401
    pass

@pytest.mark.asyncio
async def test_get_me_invalid_token_returns_401(client):
    """
    Test /users/me with invalid token.
    
    SCENARIO: Malformed JWT
    EXPECTED: 401 Unauthorized
    """
    # TODO:
    # response = client.get(
    #     "/api/v1/users/me",
    #     headers={"Authorization": "Bearer invalid-token"}
    # )
    # assert response.status_code == 401
    pass

# ============================================
# RBAC Tests (Admin Endpoints)
# ============================================

@pytest.mark.asyncio
async def test_list_users_as_admin_success(client, admin_token):
    """
    Test /users endpoint as admin.
    
    SCENARIO: Admin role
    EXPECTED: 200 OK, list of users
    """
    # TODO:
    # response = client.get(
    #     "/api/v1/users",
    #     headers={"Authorization": f"Bearer {admin_token}"}
    # )
    # assert response.status_code == 200
    # assert isinstance(response.json(), list)
    pass

@pytest.mark.asyncio
async def test_list_users_as_sales_person_returns_403(client, sales_person_token):
    """
    Test /users endpoint as non-admin.
    
    SCENARIO: Sales person role
    EXPECTED: 403 Forbidden (RBAC enforced!)
    
    CRITICAL TEST:
    - This is the RBAC test you failed in interview
    - Proves authorization is enforced
    """
    # TODO:
    # response = client.get(
    #     "/api/v1/users",
    #     headers={"Authorization": f"Bearer {sales_person_token}"}
    # )
    # assert response.status_code == 403
    # assert "Required roles" in response.json()["detail"]
    pass

# ============================================
# Performance Tests (Optional)
# ============================================

@pytest.mark.slow
@pytest.mark.asyncio
async def test_register_100_users_under_10_seconds(client):
    """
    Load test: Register 100 users.
    
    SCENARIO: Concurrent registrations
    EXPECTED: All succeed, < 10 seconds total
    
    TOOLS:
    - This: Quick smoke test
    - Locust: Real load testing
    - k6: Modern load testing (JavaScript)
    
    WHY slow marker?
    - Skip in CI (slow tests)
    - Run manually before release
    """
    import time
    # TODO:
    # start = time.time()
    # for i in range(100):
    #     client.post("/api/v1/users/register", json={
    #         "email": f"user{i}@example.com",
    #         "password": "pass123"
    #     })
    # elapsed = time.time() - start
    # assert elapsed < 10
    pass

# ============================================
# Testing Best Practices Summary
# ============================================

"""
1. TEST NAMING: test_<function>_<scenario>_<expected>
   ✅ test_register_duplicate_email_returns_409
   ❌ test_register_error

2. AAA PATTERN: Arrange-Act-Assert (clear structure)

3. ONE ASSERTION PER TEST (mostly):
   ✅ Focused tests
   ❌ 10 assertions (hard to debug failures)

4. TEST ERROR CASES (not just happy path):
   - Invalid input
   - Authentication failures
   - Authorization failures
   - Duplicate data

5. USE FIXTURES (DRY):
   - sample_user_create
   - admin_token
   - mock_db

6. MOCK EXTERNAL DEPENDENCIES:
   - Database (mongomock)
   - Email service (mock SMTP)
   - Kafka (mock producer)

7. COVERAGE GOAL: 60%+
   Run: pytest --cov=user_service --cov-report=html
   View: open htmlcov/index.html

INTERVIEW TIP:
"What's your testing strategy?"
ANSWER: "60/30/10 pyramid - 60% unit tests, 30% integration, 10% E2E. Use AAA pattern, mock external deps, target 60%+ coverage."
"""

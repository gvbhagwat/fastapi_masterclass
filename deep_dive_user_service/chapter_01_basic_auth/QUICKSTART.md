# Chapter 1: Quick Start Guide

## 🚀 Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup MongoDB
Make sure MongoDB is running locally:
```bash
# macOS
brew services start mongodb-community

# Linux
sudo systemctl start mongod

# Or use Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### 3. Initialize Database
```bash
python scripts/setup_db.py
```

This will:
- Create indexes
- Insert 5 dummy users
- Print test credentials

### 4. Run the Service
```bash
uvicorn app.main:app --reload
```

Service will be available at: `http://localhost:8000`

---

## 🧪 Testing

### Run All Tests
```bash
pytest -v
```

### With Coverage
```bash
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

---

## 📖 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

---

## 🔑 Test Credentials

All passwords: `password123`

| Phone | Email | Role |
|:---|:---|:---|
| +14155551001 | owner@company.com | company_owner |
| +14155551002 | admin@company.com | admin |
| +14155551003 | manager@company.com | sales_manager |
| +14155551004 | sales@company.com | sales_person |
| +14155551005 | (none) | sales_person |

---

## 📝 Example Usage

### 1. Register
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+14155559999",
    "password": "mypassword123",
    "full_name": "New User",
    "email": "new@example.com",
    "role": "sales_person"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "+14155551001",
    "password": "password123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Get Profile
```bash
# Copy access_token from login response
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer <access_token>"
```

---

## 📁 Project Structure

```
chapter_01_basic_auth/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app + routes
│   ├── config.py        # Settings
│   ├── database.py      # MongoDB connection
│   ├── models.py        # Pydantic models
│   └── auth.py          # JWT + hashing
├── tests/
│   ├── conftest.py      # Pytest config
│   └── test_user_service.py  # Test suite
├── scripts/
│   └── setup_db.py      # Database setup
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🎓 Learning Objectives

After completing this chapter, you understand:
- ✅ Phone-first authentication with E.164 normalization
- ✅ JWT access + refresh tokens
- ✅ Role-based access control (RBAC)
- ✅ MongoDB indexes for performance
- ✅ Audit trails (created_at, last_login)
- ✅ Testing async FastAPI apps
- ✅ Proper project structure

---

## ⏭️ Next Steps

See the main `README.md` for the full design discussion on:
- Why JWT vs Sessions
- Zanzibar migration strategy
- REST API standards

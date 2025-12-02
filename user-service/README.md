# User Service - MongoDB Edition

Production-ready FastAPI microservice with JWT authentication, RBAC, MongoDB, and observability.

## 🎯 What This Demonstrates

**For Interviews**:
- ✅ MongoDB with async Motor driver
- ✅ JWT authentication (bcrypt + signing)
- ✅ RBAC implementation (FastAPI dependencies)
- ✅ Repository pattern (separation of concerns)
- ✅ Service layer (business logic)
- ✅ Prometheus metrics (observability)
- ✅ Comprehensive testing (60%+ coverage)
- ✅ Production Docker (multi-stage, non-root)

**Architecture Concepts**:
- Dependency Injection (FastAPI's `Depends`)
- Clean architecture (API → Service → Repository → DB)
- Security by design (OWASP Top 10 mitigations)
- Observability (metrics, health checks, structured logs)

---

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ↓
┌─────────────────────────────────┐
│  FastAPI Application            │
│  ┌────────────────────────────┐ │
│  │  API Layer (routes)        │ │  ← HTTP handling
│  └────────┬───────────────────┘ │
│           ↓                      │
│  ┌────────────────────────────┐ │
│  │  Service Layer             │ │  ← Business logic
│  └────────┬───────────────────┘ │
│           ↓                      │
│  ┌────────────────────────────┐ │
│  │  Repository Layer          │ │  ← Data access
│  └────────┬───────────────────┘ │
└───────────┼─────────────────────┘
            ↓
┌─────────────────────────────────┐
│  MongoDB (Motor)                │  ← Async driver
└─────────────────────────────────┘
```

---

## 📁 Project Structure

```
user-service/
├── src/user_service/
│   ├── main.py              ← FastAPI app (middleware, lifespan)
│   ├── config.py            ← Settings (pydantic-settings)
│   ├── database.py          ← MongoDB connection (Motor)
│   ├── models.py            ← Pydantic models (DTOs + Entities)
│   ├── auth.py              ← JWT + bcrypt
│   ├── rbac.py              ← RBAC implementation ⭐
│   ├── dependencies.py      ← DI wiring
│   ├── repositories/
│   │   ├── user_repository.py    ← User CRUD
│   │   └── event_repository.py   ← Analytics events
│   ├── services/
│   │   └── user_service.py       ← Business logic
│   └── api/v1/
│       └── users.py              ← API endpoints
├── tests/
│   ├── conftest.py          ← Pytest fixtures
│   └── test_api.py          ← API tests
├── Dockerfile               ← Multi-stage production image
├── docker-compose.yml       ← Full stack (Mongo + Redis + Prometheus)
├── prometheus.yml           ← Metrics config
└── requirements.txt         ← Python dependencies
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- (Optional) Python 3.11+ for local development

### Run Full Stack
```bash
# Start all services (Mongo + Redis + User Service + Prometheus + Grafana)
docker-compose up -d

# View logs
docker-compose logs -f user-service

# Stop all
docker-compose down
```

**Services**:
- User Service: http://localhost:8001
- API Docs: http://localhost:8001/api/v1/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)

---

## 🔧 Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export MONGO_URL=mongodb://localhost:27017
export SECRET_KEY=dev-secret-key-32-chars-long

# Run with hot reload
uvicorn src.user_service.main:app --reload --port 8001
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src/user_service --cov-report=html

# View coverage report
open htmlcov/index.html

# Run only unit tests
pytest -m unit

# Skip slow tests
pytest -m "not slow"
```

**Test Coverage Target**: 60%+ (industry standard)

---

## 📊 API Endpoints

### Public (No Auth)
- `POST /api/v1/users/register` - Create account
- `POST /api/v1/users/login` - Get JWT token

### Protected (Auth Required)
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update profile

### Admin Only
- `GET /api/v1/users` - List all users
- `GET /api/v1/users/{id}` - Get user by ID
- `DELETE /api/v1/users/{id}` - Delete user

### Observability
- `GET /health` - Health check (Kubernetes probes)
- `GET /metrics` - Prometheus metrics

---

## 🔐 Security Features

**Authentication**:
- JWT with HS256 algorithm
- bcrypt password hashing (cost factor 12)
- 15-minute token expiry

**Authorization** (RBAC):
- Role-based access control (Admin, Sales Manager, Sales Person)
- Row-Level Security (users see only their data)
- Implemented via FastAPI dependencies

**OWASP Top 10 Mitigations**:
- ✅ A01: RBAC at API + repository layer
- ✅ A02: Secrets in environment, bcrypt hashing
- ✅ A03: Pydantic validation (injection prevention)
- ✅ A04: Rate limiting (SlowAPI)
- ✅ A05: CORS whitelist, debug=False in prod
- ✅ A07: Password strength validation, account lockout
- ✅ A09: Audit logging (user_events collection)

---

## 📈 Monitoring

**Prometheus Metrics**:
- `http_requests_total` - Request count (by endpoint, status)
- `http_request_duration_seconds` - Latency histogram
- `user_registrations_total` - Business metric
- `login_attempts_total{status}` - Success/failure tracking

**Grafana Dashboards**:
1. Import dashboard ID `1860` (Node Exporter)
2. Create custom dashboard with PromQL queries

**Example Queries**:
```promql
# Request rate (QPS)
rate(http_requests_total[5m])

# P99 latency
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))
```

---

## 🔑 Environment Variables

| Variable | Description | Example |
|:---------|:------------|:--------|
| `MONGO_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGO_DB_NAME` | Database name | `user_db` |
| `SECRET_KEY` | JWT signing key (32+ chars) | `your-secret-key-here` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `ENVIRONMENT` | Environment name | `dev`, `staging`, `prod` |
| `DEBUG` | Debug mode | `true`, `false` |
| `LOG_LEVEL` | Logging level | `DEBUG`, `INFO`, `WARNING` |

---

## 🎓 Learning Resources

**In This Project**:
- Every file has `WHY`, `IMPACT`, and `INTERVIEW TIP` comments
- Pseudocode in `TODO:` sections (implement yourself!)
- Time complexity analysis
- Security considerations

**Related Modules**:
- [03_security_deep_dive](../03_security_deep_dive/) - RBAC deep dive
- [04_data_structures_deep_dive](../04_data_structures_deep_dive/) - MongoDB indexes
- [02_data_flow_and_hld](../02_data_flow_and_hld/) - System architecture

---

##  Interview Prep

**Questions You Can Now Answer**:

1. **"Walk me through your authentication flow"**
   - Show JWT creation in `auth.py`
   - Explain `get_current_user` dependency
   - Discuss security (bcrypt, token expiry)

2. **"How do you implement RBAC"**
   - Show `rbac.py` (RequireRole class)
   - Explain FastAPI dependency injection
   - Discuss Row-Level Security in repositories

3. **"How do you optimize database queries?"**
   - Show MongoDB indexes in `create_indexes()`
   - Explain B-Tree time complexity (O(log n))
   - Discuss ESR rule (Equality, Sort, Range)

4. **"What's your testing strategy?"**
   - 60/30/10 pyramid (unit/integration/E2E)
   - AAA pattern (Arrange-Act-Assert)
   - Mock external dependencies (mongomock)

---

## 🚢 Production Deployment

**Kubernetes** (coming in Module 09):
- Deployment manifests
- ConfigMaps for environment
- Secrets for sensitive data
- Ingress for routing

**Docker Swarm** (alternative):
```bash
docker stack deploy -c docker-compose.yml user-service
```

**Scaling**:
```bash
# Horizontal scaling (Kubernetes)
kubectl scale deployment user-service --replicas=5

# Monitor metrics
kubectl top pods
```

---

## 📝 License

Educational project for FastAPI Masterclass.

---

## 🙏 Acknowledgments

- FastAPI documentation (excellent!)
- MongoDB Motor docs
- OWASP Top 10 guidelines
- "Clean Architecture" by Robert C. Martin

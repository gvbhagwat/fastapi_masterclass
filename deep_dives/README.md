# Deep Dives - Technical Reference Material

These are detailed, standalone articles on specific topics. Read when you need deep understanding.

## 📚 Available Deep Dives

### 1. [Billion-Scale Auth & RBAC](./billion_scale_auth.md) 🆕
**When to read**: Designing for 10M+ users or preparing for Staff Engineer interviews.
**Topics**:
- **Bloom Filters**: Rejecting invalid users without DB hits.
- **Caching**: Redis strategy for hot users.
- **Sharding**: Horizontal scaling by User ID.
- **Zanzibar**: Google's global authorization system (ReBAC).
- **Latency Math**: Why `bcrypt` kills performance and how to fix it.

**Key Takeaway**: At scale, you need probabilistic data structures (Bloom Filters) and graph-based auth (Zanzibar).

---

### 2. [MongoDB vs Postgres](./mongodb_vs_postgres.md)
**When to read**: Deciding which database to use
**Topics**:
- ACID transactions comparison
- Schema flexibility (JSON vs rigid schema)
- Query patterns (joins vs embedded documents)
- Performance characteristics
- Use cases for each

**Key Takeaway**: MongoDB for flexible schemas + horizontal scaling, Postgres for complex joins + strict consistency

---

### 3. [FastAPI Internals](./fastapi_internals.md)
**When to read**: Need to understand async/await performance
**Topics**:
- Request lifecycle (Uvicorn → Starlette → FastAPI)
- Python GIL (Global Interpreter Lock)
- Async vs threads vs multiprocessing
- Event loop internals
- Why FastAPI is fast

**Key Takeaway**: FastAPI + async = handle 1000s of concurrent requests with 1 thread (GIL doesn't matter for I/O!)

---

### 4. [Rate Limiting in Production](./rate_limiting.md)
**When to read**: Implementing production rate limiting
**Topics**:
- Token Bucket algorithm
- Redis-backed shared state
- Handling Cloudflare/ALB proxy IPs
- Distributed rate limiting
- SlowAPI implementation

**Key Takeaway**: Use Redis for shared state, trust X-Forwarded-For with whitelist

---

### 5. [Microservice Boundaries](./microservice_boundaries.md)
**When to read**: Deciding when to split services
**Topics**:
- Decision tree (when to split)
- Team ownership patterns
- Communication patterns (REST vs Kafka)
- Circuit Breaker pattern
- Saga pattern (distributed transactions)

**Key Takeaway**: Split by team boundaries, not technical layers

---

## 🎯 How to Use Deep Dives

### Quick Reference
- Stuck? → Find relevant deep dive → Read specific section

### Deep Study
- Read entire deep dive → Take notes → Implement in your project

### Interview Prep
- Read all 5 → Understand tradeoffs → Practice explaining

---

## 📊 Related Modules

**Deep dives complement the main modules**:

| Deep Dive | Related Module | Why |
|:----------|:---------------|:----|
| Billion-Scale Auth | 03_security_deep_dive | Scaling RBAC & Auth |
| MongoDB vs Postgres | 03_data_structures | Understand DB internals |
| FastAPI Internals | 01_hld | Why async architecture |
| Rate Limiting | 02_security_foundations | Production OWASP A04 |
| Microservice Boundaries | 01_hld | When to split services |

---

## 🔗 Citations

All deep dives include citations to expert articles:

- **Auth**: Google Zanzibar paper, Facebook Engineering blog
- **MongoDB**: Official docs, MongoDB University
- **FastAPI**: Starlette docs, ASGI specification
- **Rate Limiting**: Redis docs, SlowAPI source
- **Microservices**: microservices.io, Martin Fowler blog

---

**Return to**: [START_HERE.md](../START_HERE.md)

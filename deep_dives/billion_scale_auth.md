# Comprehensive Guide: Authentication at Every Scale
## From 10K Users to 1 Billion Users

This guide takes you on a journey from a standard enterprise application to a massive, billion-user scale system like Facebook or Google.

---

## 📚 Table of Contents
1.  **Chapter 1**: The Enterprise Foundation (10K Users)
2.  **Chapter 2**: Adding MFA (AWS Cognito / Auth0 / Okta)
3.  **Chapter 3**: Single Sign-On (SSO) & Federation
4.  **Chapter 4**: The Billion-User Architecture
5.  **Chapter 5**: The Deepest Dive: Bloom Filters & Redis Clustering
6.  **Chapter 6**: Operational Excellence (Maintenance & Caching)

---

# Chapter 1: The Enterprise Foundation (10K Users)

### Scenario
You are building a B2B SaaS app. You have 10,000 users.
**Goal**: Secure, reliable login with standard features.

### Architecture
*   **App**: FastAPI (Monolith or Microservice).
*   **DB**: MongoDB (Single Replica Set).
*   **Auth**: JWT (Stateless).
*   **Passwords**: `bcrypt` (Salted & Hashed).

### The Flow
1.  **Client** sends `POST /login {email, password}`.
2.  **API** queries MongoDB: `db.users.find_one({"email": email})`.
3.  **API** verifies hash: `bcrypt.verify(password, user.hash)`.
4.  **API** returns JWT.

### Latency Analysis (Happy Path)
*   Network: 50ms
*   DB Lookup: 2ms (Indexed)
*   Bcrypt: **100ms** (Intentional slowness for security)
*   **Total**: ~152ms
*   **Verdict**: Acceptable for 10K users.

---

# Chapter 2: Adding MFA (via OAuth 2.0 / OIDC)

### The Norm
You are correct: **MFA is the norm**.
Most companies do **not** build this from scratch. They delegate to Identity Providers (IdPs) using **OAuth 2.0 / OpenID Connect (OIDC)**:
*   **AWS Cognito**
*   **Google Firebase Auth**
*   **Auth0 / Okta**

### Why Delegate?
*   **Security**: They handle SMS delivery, TOTP (Google Authenticator) rotation, and recovery codes.
*   **Compliance**: SOC2 / HIPAA compliance is easier when using a certified provider.

### System Design: The "Hybrid" Approach
You keep your User DB for profile data, but offload *Auth* to the provider.

```mermaid
flowchart LR
    Client["Client"]
    App["FastAPI Service"]
    Provider["AWS Cognito / Auth0"]
    DB[("MongoDB (Profile Data)")]

    Client -- "1. Login (User/Pass)" --> Provider
    Provider -- "2. Challenge (MFA)" --> Client
    Client -- "3. Verify MFA" --> Provider
    Provider -- "4. Return ID Token (JWT)" --> Client
    
    Client -- "5. Request + JWT" --> App
    App -- "6. Verify JWT Signature" --> App
    App -- "7. Fetch Profile" --> DB
```

### Codebase Changes (FastAPI)
Instead of `bcrypt.verify`, you now verify the **Provider's Signature** (OIDC Standard).

```python
# dependencies.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
import jwt

# AWS Cognito Public Keys (cached)
JWKS_CLIENT = PyJWKClient("https://cognito-idp.us-east-1.amazonaws.com/...")

async def verify_cognito_token(token: str = Depends(HTTPBearer())):
    signing_key = JWKS_CLIENT.get_signing_key_from_jwt(token.credentials)
    try:
        payload = jwt.decode(
            token.credentials,
            signing_key.key,
            algorithms=["RS256"],
            audience="YOUR_APP_CLIENT_ID"
        )
        return payload # Contains 'sub' (User ID)
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
```

### Latency Impact
*   **Login**: Slower (External calls to AWS/Okta). ~500ms - 1s (includes user typing MFA).
*   **API Requests**: **Faster!** No `bcrypt`. Just JWT signature verification (CPU fast) + DB lookup.
    *   Signature Verify: < 0.1ms
    *   DB Lookup: 2ms
    *   **Total**: < 55ms

---

# Chapter 3: Single Sign-On (SSO) & OAuth 2.0

### What is SSO?
SSO allows users to log in with their existing corporate credentials (e.g., "Log in with Google Workspace" or "Log in with Microsoft Azure AD"). This relies heavily on the **OAuth 2.0** and **SAML** protocols.

### Why is it important?
1.  **UX**: No new passwords to remember.
2.  **Security**: IT admins can revoke access centrally. If an employee leaves, they disable the Google account, and access to YOUR app is instantly revoked.
3.  **Enterprise Sales**: Large companies **require** SSO.

### Implementation
*   **Protocol**: SAML 2.0 (Legacy/Enterprise) or **OIDC (Modern OAuth)**.
*   **Flow**:
    1.  User clicks "Login with SSO".
    2.  App redirects to Identity Provider (IdP).
    3.  User logs in at IdP.
    4.  IdP redirects back to App with a `code` (OAuth Authorization Code Flow).
    5.  App exchanges `code` for `token`.

---

# Chapter 4: The Billion-User Architecture

### The Problem
*   **Scale**: 1 Billion Users.
*   **Traffic**: 500k logins/second.
*   **Data**: Petabytes of user data.
*   **Constraint**: `bcrypt` at 100ms * 500k req/s = Impossible CPU load.

### The Solution
We need to **reject bad requests early** and **cache aggressively**.

### Architecture Overview
1.  **Edge Layer**: Bloom Filters (Reject invalid users instantly).
2.  **Cache Layer**: Redis Cluster (Store hot credentials).
3.  **Compute Layer**: C++ / Rust Workers (Optimized hashing).
4.  **Storage Layer**: Sharded MongoDB (Horizontal Scale).

---

# Chapter 5: The Deepest Dive (Bloom Filters & Redis)

## 5.1 Bloom Filters
**"Where does it live?"**
*   **Location**: It lives in **RAM** at the **Edge** (API Gateway or a dedicated lightweight "Pre-Auth" Service).
*   **Who implements it?**: Usually implemented as a sidecar (Envoy filter) or a high-performance Redis module (`RedisBloom`).
*   **The Data**: It stores `hash(email)` or `hash(uuid)`.

### Code: Bloom Filter with UUIDs
Using `pybloom_live` (Python) or similar logic.

```python
import uuid
from pybloom_live import ScalableBloomFilter

# 1. Initialize (Capacity: 1 Billion, Error Rate: 0.1%)
# This takes ~1.5 GB of RAM. Feasible for a modern server!
bf = ScalableBloomFilter(mode=ScalableBloomFilter.SMALL_SET_GROWTH, error_rate=0.001)

# 2. Loading Data (Maintenance Job)
def load_users(user_list):
    for user in user_list:
        # We add the EMAIL, not the UUID, because login uses email
        bf.add(user.email) 

# 3. The Check (FastAPI Middleware / Dependency)
async def check_user_exists(email: str):
    if email not in bf:
        # ❌ DEFINITELY NOT in DB
        # Return 404/401 immediately. 
        # Latency: 0.005ms. DB Load: 0.
        raise HTTPException(401, "Invalid credentials")
    
    # ✅ POSSIBLY in DB
    # Proceed to Redis/DB check
    return True
```

## 5.2 Redis Clustering & Sharding
**"Redis is not vertically scaled."**
Correct. Redis is single-threaded. To scale, we use **Redis Cluster**.

*   **Sharding**: Redis Cluster automatically splits keys across 1000+ nodes.
*   **Key**: `user:{email}`.
*   **Algorithm**: `CRC16(key) % 16384`.

### Functional Diagram: The Login Flow

```mermaid
flowchart TD
    Req["Login Request (email, pass)"]
    BF["Bloom Filter (In-Memory)"]
    Redis["Redis Cluster (Cache)"]
    DB[("Sharded MongoDB")]
    Worker["Auth Worker (Hashing)"]
    
    Req --> BF
    
    BF -- "Not Found (99.9% accurate)" --> Reject["401 Unauthorized (0ms)"]
    BF -- "Maybe Found" --> Redis
    
    Redis -- "Cache Hit (Hot User)" --> Worker
    Redis -- "Cache Miss" --> DB
    
    DB -- "Found" --> UpdateCache["Update Redis"]
    UpdateCache --> Worker
    
    Worker -- "Verify Hash" --> Success["200 OK (JWT)"]
```

## 5.3 Latency Analysis (Billion Scale)

| Path | Step | Time | Why? |
|:---|:---|:---|:---|
| **Failure (Invalid User)** | Bloom Filter | **0.05ms** | In-memory bit check. No I/O. |
| **Happy (Hot User)** | Redis Get | 1ms | In-memory network call. |
| | Hash Verify | 10ms | Optimized Worker. |
| | **Total** | **~12ms** | Blazing fast. |
| **Happy (Cold User)** | Redis Miss | 1ms | |
| | DB Fetch | 5ms | Indexed Sharded Query. |
| | **Total** | **~20ms** | Still very fast. |

---

# Chapter 6: Operational Excellence

## 6.1 Cache Updates & Invalidation
*   **Write-Through**: When a user changes their password, update DB *and* Redis immediately.
*   **TTL (Time To Live)**: Set Redis keys to expire in 24 hours. This clears out "cold" users automatically.

## 6.2 Periodic Maintenance
*   **Bloom Filter Rebuild**: As users register, the Bloom Filter fills up.
    *   **Strategy**: Every night, a batch job rebuilds a fresh Bloom Filter and pushes it to the API servers.
    *   **Blue/Green**: Load new filter into memory, then switch traffic.

## 6.3 Database Indexes (The Foundation)
Even with Redis, your DB must be optimized.
*   **Sharding**: Shard by `_id` (UUID).
*   **Indexes**:
    *   `{ "email": 1 }` (Unique, Sparse).
    *   `{ "role": 1, "is_active": 1 }` (Compound).

---

## 🏁 Summary
1.  **Start Simple**: Monolith + MongoDB + bcrypt (Chapter 1).
2.  **Add Security**: Delegate MFA to AWS/Auth0 (Chapter 2).
3.  **Scale Up**: Add Redis Caching for hot users.
4.  **Scale Massive**: Add Bloom Filters to protect your DB from invalid traffic.

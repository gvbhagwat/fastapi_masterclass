# OWASP Top 10 (2021) for FastAPI Applications

**Why This Matters for Interviews**:
- "How do you prevent X attack?" ← X is always from OWASP Top 10
- Shows security awareness (required for Staff/Principal roles)
- Real breaches map to these vulnerabilities

## A01:2021 – Broken Access Control ⭐ #1 Risk

### What It Is
Users accessing resources they shouldn't (e.g., viewing other users' data).

### Example Vulnerability
```python
# ❌ BAD: No authorization check
@app.get("/api/v1/leads/{lead_id}")
async def get_lead(lead_id: str):
    lead = await db.leads.find_one({"_id": lead_id})
    return lead  # ANY user can access ANY lead!
```

### FastAPI Mitigation
```python
# ✅ GOOD: RBAC + Row-Level Security
from .rbac import RequireOwnership, sales_team

@app.get("/api/v1/leads/{lead_id}")
async def get_lead(
    lead_id: str,
    current_user: User = Depends(sales_team),
    _: bool = Depends(RequireOwnership("lead"))
):
    # RLS filter applied in repository
    lead = await lead_repo.find_by_id_with_rls(lead_id, current_user)
    if not lead:
        raise HTTPException(status_code=404)  # Don't leak existence!
    return lead
```

**Key Controls**:
1. ✅ RBAC dependency (`sales_team`)
2. ✅ Ownership check (`RequireOwnership`)
3. ✅ Row-Level Security in repository
4. ✅ Same error for "not found" and "not authorized" (info leak prevention)

---

## A02:2021 – Cryptographic Failures

### What It Is
Sensitive data exposed (passwords, API keys, PII).

### Example Vulnerabilities
```python
# ❌ BAD: Password in plain text
user = {"email": "user@example.com", "password": "secret123"}

# ❌ BAD: Weak hashing (SHA256 is too fast!)
import hashlib
hashed = hashlib.sha256(password.encode()).hexdigest()

# ❌ BAD: Hardcoded secret
SECRET_KEY = "my-secret-key-123"
```

### FastAPI Mitigation
```python
# ✅ GOOD: bcrypt with cost factor
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
hashed_password = pwd_context.hash(password)  # ~100ms (intentionally slow!)

# ✅ GOOD: Environment-based secrets
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = Field(..., min_length=32)
    model_config = SettingsConfigDict(env_file=".env")
```

**Key Controls**:
1. ✅ bcrypt (slow hashing, defeats brute force)
2. ✅ Secrets in environment variables
3. ✅ Never log passwords/tokens
4. ✅ HTTPS only (TLS 1.2+)

---

## A03:2021 – Injection

### What It Is
Attacker injects malicious code (SQL, NoSQL, command injection).

### NoSQL Injection Example
```javascript
// Vulnerable MongoDB query
db.users.find({ email: user_input })

// Attack: user_input = {"$ne": null}
// Result: Returns ALL users!
```

### FastAPI Mitigation
```python
# ❌ BAD: Direct dict construction from user input
@app.get("/api/v1/users")
async def list_users(email: str):
    # If email = '{"$ne": null}', MongoDB injects!
    users = await db.users.find({"email": email}).to_list()
    return users

# ✅ GOOD: Pydantic validation
from pydantic import EmailStr

class UserQuery(BaseModel):
    email: EmailStr  # Validates email format!

@app.get("/api/v1/users")
async def list_users(query: UserQuery):
    # email is guaranteed to be a valid email string
    users = await db.users.find({"email": query.email}).to_list()
    return users
```

**Key Controls**:
1. ✅ Pydantic validation (type checking)
2. ✅ Never use `eval()`, `exec()`, or string templates for queries
3. ✅ Parameterized queries (Motor does this by default)
4. ✅ Input sanitization

---

## A04:2021 – Insecure Design

### What It Is
Designed without security from the start (e.g., no rate limiting).

### FastAPI Mitigation
```python
# ✅ GOOD: Rate limiting from day 1
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, storage_uri="redis://redis:6379")

@app.post("/api/v1/users/login")
@limiter.limit("5/minute")  # Max 5 login attempts per minute
async def login(credentials: UserLogin):
    # Prevents brute force attacks
    pass
```

**Key Controls**:
1. ✅ Rate limiting (slowapi)
2. ✅ Account lockout after N failed attempts
3. ✅ CAPTCHA for sensitive operations
4. ✅ Security requirements in HLD (Module 01)

---

## A05:2021 – Security Misconfiguration

### What It Is
Default configs, verbose errors, unnecessary features enabled.

### Example Vulnerabilities
```python
# ❌ BAD: Debug mode in production
app = FastAPI(debug=True)  # Leaks stack traces!

# ❌ BAD: CORS allows everything
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ANY website can call your API!
    allow_credentials=True
)
```

### FastAPI Mitigation
```python
# ✅ GOOD: Environment-based config
from .config import settings

app = FastAPI(debug=settings.DEBUG)  # False in prod

# ✅ GOOD: Strict CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Whitelist only
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization"]
)
```

**Key Controls**:
1. ✅ `debug=False` in production
2. ✅ Strict CORS policy
3. ✅ Remove unused dependencies
4. ✅ Security headers (HSTS, CSP, X-Frame-Options)

---

## A07:2021 – Identification and Authentication Failures

### What It Is
Weak passwords, no MFA, session fixation.

### FastAPI Mitigation
```python
# ✅ Password strength validation
from pydantic import validator

class UserCreate(BaseModel):
    password: str
    
    @validator("password")
    def validate_password(cls, v):
        if len(v) < 12:
            raise ValueError("Password must be at least 12 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain uppercase")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain digit")
        return v

# ✅ Brute force protection
login_attempts = {}  # Use Redis in production

@app.post("/api/v1/users/login")
async def login(credentials: UserLogin, request: Request):
    ip = request.client.host
    
    if login_attempts.get(ip, 0) > 5:
        raise HTTPException(status_code=429, detail="Too many attempts")
    
    user = await authenticate(credentials)
    if not user:
        login_attempts[ip] = login_attempts.get(ip, 0) + 1
        raise HTTPException(status_code=401)
    
    login_attempts.pop(ip, None)  # Reset on success
    return create_access_token(user)
```

---

## A08:2021 – Software and Data Integrity Failures

### What It Is
Unsigned packages, insecure CI/CD, no integrity checks.

### Mitigation
```bash
# ✅ GOOD: Use lockfiles (poetry.lock, requirements.txt with hashes)
pip install --require-hashes -r requirements.txt

# ✅ GOOD: Verify Docker images
docker pull mongo@sha256:abc123...  # Use digest, not :latest

# ✅ GOOD: Sign commits
git config --global commit.gpgsign true
```

---

## A09:2021 – Security Logging and Monitoring Failures

### What It Is
No audit logs, can't detect breaches.

### FastAPI Mitigation
```python
# ✅ GOOD: Audit logging
async def log_security_event(event_type: str, user_id: str, data: dict):
    await db.security_events.insert_one({
        "event_type": event_type,  # "login_failure", "authorization_failure"
        "user_id": user_id,
        "data": data,
        "timestamp": datetime.now()
    })

@app.post("/api/v1/users/login")
async def login(credentials: UserLogin):
    try:
        user = await authenticate(credentials)
        await log_security_event("login_success", user.id, {})
        return create_token(user)
    except AuthenticationError:
        await log_security_event("login_failure", None, {"email": credentials.email})
        raise
```

**What to Log**:
1. Failed login attempts
2. Authorization failures
3. Admin actions (delete user, etc.)
4. Unusual patterns (100 requests in 1 second)

---

## A10:2021 – Server-Side Request Forgery (SSRF)

### What It Is
Attacker makes server request internal resources.

### Example Vulnerability
```python
# ❌ BAD: User controls URL
@app.get("/api/v1/proxy")
async def proxy(url: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)  # Attacker: url=http://169.254.169.254/metadata
        return response.json()
```

### FastAPI Mitigation
```python
# ✅ GOOD: Whitelist allowed domains
ALLOWED_DOMAINS = ["api.github.com", "api.stripe.com"]

@app.get("/api/v1/proxy")
async def proxy(url: HttpUrl):  # Pydantic validates URL format
    domain = urlparse(str(url)).netloc
    if domain not in ALLOWED_DOMAINS:
        raise HTTPException(status_code=400, detail="Domain not allowed")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(str(url))
        return response.json()
```

---

## Summary: Defense Checklist

Before deploying to production, verify:

- [ ] RBAC implemented (A01)
- [ ] Secrets in environment variables (A02)
- [ ] Pydantic validation on all inputs (A03)
- [ ] Rate limiting enabled (A04)
- [ ] `debug=False` in production (A05)
- [ ] Password strength validation (A07)
- [ ] Audit logging for security events (A09)
- [ ] URL whitelist if proxying (A10)

## Interview Prep

**Question**: "How do you prevent NoSQL injection?"

**Answer**:
1. "I use Pydantic for input validation..."
2. "Show UserQuery with EmailStr type"
3. "Explain MongoDB's parameterized queries"
4. "Mention never using string templates for queries"

## Citations

1. **OWASP Top 10 (2021)**: [Official Report](https://owasp.org/Top10/)
2. **FastAPI Security**: [Docs](https://fastapi.tiangolo.com/tutorial/security/)
3. **NoSQL Injection**: [OWASP Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html)

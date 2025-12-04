# Deep Dive: JSON Web Tokens (JWT) vs Sessions

**"Stateless vs Stateful Authentication"**

This guide explains the mechanics of JWTs, why we use them in microservices, and how to secure them properly.

---

## 1. The Core Difference

| Feature | Session Auth (Stateful) | JWT Auth (Stateless) |
|:---|:---|:---|
| **State** | Stored on Server (Memory/Redis/DB) | Stored on Client (Token) |
| **Format** | Opaque String (`sess_123abc`) | JSON Object (Base64 Encoded) |
| **Verification** | DB Lookup required | CPU-only (Signature check) |
| **Scalability** | Harder (Needs sticky sessions or central Redis) | Easier (Any server can verify) |
| **Revocation** | Easy (Delete session from DB) | Hard (Token is valid until expiry) |
| **Client** | Browsers (Cookies) | Mobile, Web, IoT (Headers) |

### ❌ The Old Way: Sessions
1.  User logs in.
2.  Server creates session `123` in Redis.
3.  Server sends `Set-Cookie: session=123`.
4.  **Scaling Problem**: If Redis goes down, *everyone* is logged out. If you have 100 microservices, they all need to hit Redis to check the session.

### ✅ The Modern Way: JWTs
1.  User logs in.
2.  Server signs a JSON object: `{"user_id": "123", "role": "admin"}`.
3.  Server sends token.
4.  **Scaling Win**: Microservice A and Microservice B can both verify the token independently using the Public Key (or shared Secret). No DB lookup needed.

---

## 2. Anatomy of a JWT

A JWT has three parts separated by dots (`.`):
`aaaaaa.bbbbbb.cccccc`

### Part 1: Header (Algorithm)
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

### Part 2: Payload (Claims)
**This is visible to the user! Do not put secrets here.**
```json
{
  "sub": "1234567890",        // Subject (User ID)
  "name": "John Doe",         // Custom claim
  "role": "admin",            // Custom claim (for RBAC)
  "iat": 1516239022,          // Issued At
  "exp": 1516242622           // Expiration Time
}
```

### Part 3: Signature
Used to verify the token hasn't been tampered with.
```
HMACSHA256(
  base64UrlEncode(header) + "." +
  base64UrlEncode(payload),
  secret_key
)
```

---

## 3. Security Best Practices 🛡️

### 1. Always set an Expiration (`exp`)
*   **Why**: If a token is stolen, it's valid forever unless it expires.
*   **Recommendation**: Short-lived Access Tokens (15-30 mins).

### 2. Use Strong Signing Algorithms
*   **HS256 (Symmetric)**: Fast. Uses a shared secret. Good for monoliths.
*   **RS256 (Asymmetric)**: Uses Private/Public keys. Good for microservices (Auth Service signs with Private, others verify with Public).
*   **Avoid**: `none` algorithm (allows anyone to forge tokens).

### 3. Don't Store Sensitive Data
*   **Bad**: `{"password": "...", "social_security": "..."}`
*   **Why**: Anyone can Base64 decode the payload.
*   **Good**: `{"sub": "user_id", "role": "admin"}`

### 4. HTTPS is Mandatory
*   **Why**: Tokens are sent in headers. If you use HTTP, anyone on the WiFi can sniff the token and impersonate the user.

---

## 4. The "Revocation" Problem

**Scenario**: You fire an employee. They still have a valid JWT for 30 minutes. How do you stop them?

### Strategy A: Short Expiry + Refresh Tokens (Recommended)
*   **Access Token**: Expires in 15 mins.
*   **Refresh Token**: Expires in 7 days (Stored in DB).
*   **Revocation**: Delete the Refresh Token from DB.
*   **Result**: The employee has access for at most 15 mins. When they try to refresh, they are denied.

### Strategy B: Blacklist / Denylist
*   Store "Revoked Token IDs" (`jti`) in Redis with a TTL equal to the token's expiry.
*   **Check**: Middleware checks Redis on every request.
*   **Trade-off**: Reintroduces state (Redis lookup), negating some stateless benefits.

### Strategy C: Token Versioning
*   Add `token_version: 1` to User DB and JWT Payload.
*   **Revocation**: Increment User's `token_version` in DB to 2.
*   **Check**: Middleware checks `if token.version == user.version`.
*   **Trade-off**: Requires DB lookup (but can be cached).

---

## 5. Implementation in FastAPI

```python
from jose import jwt, JWTError

SECRET_KEY = "super_secret"
ALGORITHM = "HS256"

def create_token(data: dict):
    to_encode = data.copy()
    # Always add expiration!
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

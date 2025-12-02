"""
JWT authentication utilities.

WHY JWT instead of sessions?
- Stateless: No database lookup on every request (fast!)
- Scalable: Works with load balancers (no sticky sessions)
- Microservices: Token can be validated by other services

TRADEOFFS:
- ✅ Scalability (no shared session store)
- ❌ Revocation (can't invalidate tokens immediately)
- Mitigation: Short expiry (30 min) + refresh tokens
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from .config import settings

# Password hashing context
# WHY bcrypt instead of SHA256?
# - Bcrypt is designed to be SLOW (defends against brute force)
# - SHA256 is designed to be FAST (bad for passwords!)
#
# IMPACT:
# - Bcrypt: ~100ms to hash (attacker: 10 passwords/second)
# - SHA256: ~0.1ms to hash (attacker: 10,000 passwords/second!)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Hash password using bcrypt.
    
    PSEUDOCODE:
    1. Generate random salt (16 bytes)
    2. Combine salt + password
    3. Run bcrypt with cost factor (default: 12 rounds)
    4. Return: $2b$12$<salt><hash>
    
    WHY cost factor 12?
    - Balance: Secure enough (2^12 = 4096 iterations) but not too slow
    - Tunable: Can increase to 14 in future as CPUs get faster
    
    TIME COMPLEXITY: O(2^cost) - exponential!
    """
    # TODO: return pwd_context.hash(password)
    pass

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password against hash.
    
    PSEUDOCODE:
    1. Extract salt from hashed_password
    2. Hash plain_password with same salt
    3. Compare: new_hash == stored_hash (constant-time comparison!)
    
    WHY constant-time comparison?
    - Timing attacks: Attacker measures response time
    - Variable-time: Can deduce password length/characters
    - Constant-time: Always same duration (secure!)
    """
    # TODO: return pwd_context.verify(plain_password, hashed_password)
    pass

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token.
    
    PSEUDOCODE:
    1. Copy payload data (user_id, role, etc.)
    2. Add expiry claim (exp): current_time + expires_delta
    3. Add issued-at claim (iat): current_time
    4. Encode with SECRET_KEY using HS256 algorithm
    5. Return: header.payload.signature (base64 encoded)
    
    JWT Structure:
    {
      "user_id": "uuid-123",
      "role": "admin",
      "exp": 1735714800,  # Unix timestamp
      "iat": 1735711200
    }
    
    WHY include expiry?
    - Security: Stolen token becomes useless after 30 min
    - No need for token blacklist (stateless!)
    
    IMPACT:
    - Short expiry (✅): Limited damage if token stolen
    - Long expiry (❌): Token valid for days/weeks (dangerous!)
    """
    # TODO: 
    # to_encode = data.copy()
    # expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))
    # to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    # return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    pass

def decode_access_token(token: str) -> dict:
    """
    Decode and validate JWT token.
    
    PSEUDOCODE:
    1. Split token: header, payload, signature
    2. Verify signature using SECRET_KEY
    3. Check expiry: exp > current_time
    4. Return payload if valid, raise JWTError if invalid
    
    SECURITY CHECKS:
    - Signature verification (prevents tampering)
    - Expiry check (prevents replay attacks)
    - Algorithm check (prevents "alg: none" attack)
    
    IMPACT:
    - Invalid signature: Token was modified (reject!)
    - Expired token: User must re-login (security!)
    """
    # TODO:
    # try:
    #     payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    #     return payload
    # except JWTError:
    #     raise ValueError("Invalid token")
    pass

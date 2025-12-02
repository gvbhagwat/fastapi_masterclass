# Deep Dive: Rate Limiting in Production

## The Problem

You deploy your API behind:
1. **Cloudflare** (CDN + DDoS protection)
2. **AWS ALB** (Application Load Balancer)
3. **3 FastAPI instances** (autoscaling)

**Question**: How does `slowapi` work in this setup?

## Naive Approach (BROKEN)

### Bad Code (In-Memory Rate Limiter)
```python
# slowapi with default in-memory storage
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/data")
@limiter.limit("5/minute")
async def get_data():
    return {"data": "..."}
```

**What happens?**
```
User sends 6 requests:
Request 1 → ALB → FastAPI Instance #1 (counter: 1/5) ✅
Request 2 → ALB → FastAPI Instance #2 (counter: 1/5) ✅
Request 3 → ALB → FastAPI Instance #1 (counter: 2/5) ✅
Request 4 → ALB → FastAPI Instance #3 (counter: 1/5) ✅
Request 5 → ALB → FastAPI Instance #2 (counter: 2/5) ✅
Request 6 → ALB → FastAPI Instance #1 (counter: 3/5) ✅

⚠️ USER SENT 6 REQUESTS BUT NONE WERE BLOCKED!
```

**Why?** Each instance has its own in-memory counter. They don't share state.

## Correct Approach (Redis)

### Good Code (Shared Redis)
```python
from slowapi import Limiter
from slowapi.util import get_remote_address
import redis.asyncio as redis

# ✅ USE REDIS (shared across all instances)
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="redis://redis:6379"
)

@app.get("/api/data")
@limiter.limit("5/minute")
async def get_data():
    return {"data": "..."}
```

**How it works internally:**
```python
# slowapi internals (simplified)
async def check_rate_limit(key: str, limit: int, window: int):
    # 1. Increment counter in Redis
    current = await redis.incr(f"rate_limit:{key}")
    
    # 2. Set expiry on first request
    if current == 1:
        await redis.expire(f"rate_limit:{key}", window)
    
    # 3. Check if over limit
    if current > limit:
        raise RateLimitExceeded()
```

**Timeline**:
```
User sends 6 requests:
Request 1 → Instance #1 → Redis INCR rate_limit:1.2.3.4 → 1/5 ✅
Request 2 → Instance #2 → Redis INCR rate_limit:1.2.3.4 → 2/5 ✅
Request 3 → Instance #1 → Redis INCR rate_limit:1.2.3.4 → 3/5 ✅
Request 4 → Instance #3 → Redis INCR rate_limit:1.2.3.4 → 4/5 ✅
Request 5 → Instance #2 → Redis INCR rate_limit:1.2.3.4 → 5/5 ✅
Request 6 → Instance #1 → Redis INCR rate_limit:1.2.3.4 → 6/5 ❌ 429 Too Many Requests
```

## The IP Address Problem (Cloudflare)

### Problem: ALB Sees Cloudflare's IP
```python
# Bad Code
limiter = Limiter(key_func=get_remote_address)

# ⚠️ get_remote_address() returns the ALB's IP (10.0.1.5), not the user's IP!
# Every user looks like the same IP to FastAPI
```

### Solution: Trust Proxy Headers
```python
from slowapi import Limiter
from fastapi import Request

def get_real_ip(request: Request) -> str:
    # ✅ Cloudflare adds CF-Connecting-IP header
    if "CF-Connecting-IP" in request.headers:
        return request.headers["CF-Connecting-IP"]
    
    # Fallback to X-Forwarded-For (ALB adds this)
    if "X-Forwarded-For" in request.headers:
        # Format: "user_ip, cloudflare_ip, alb_ip"
        return request.headers["X-Forwarded-For"].split(",")[0].strip()
    
    # Last resort (local dev)
    return request.client.host

limiter = Limiter(key_func=get_real_ip, storage_uri="redis://redis:6379")
```

## Advanced: Token Bucket Algorithm

SlowAPI uses a simple counter. In production, you might want **Token Bucket**.

### Token Bucket Implementation
```python
import time
import redis.asyncio as redis

class TokenBucket:
    def __init__(self, rate: int, capacity: int):
        self.rate = rate  # tokens per second
        self.capacity = capacity
        self.redis = redis.Redis()
    
    async def consume(self, key: str, tokens: int = 1) -> bool:
        now = time.time()
        
        # Get current state from Redis
        state = await self.redis.hgetall(f"bucket:{key}")
        if not state:
            # Initialize bucket
            state = {"tokens": self.capacity, "last_update": now}
        
        # Refill tokens based on time elapsed
        elapsed = now - float(state["last_update"])
        refill = elapsed * self.rate
        current_tokens = min(self.capacity, float(state["tokens"]) + refill)
        
        # Try to consume
        if current_tokens >= tokens:
            current_tokens -= tokens
            await self.redis.hset(
                f"bucket:{key}",
                mapping={"tokens": current_tokens, "last_update": now}
            )
            return True  # ✅ Allowed
        else:
            return False  # ❌ Rate limited
```

**Why Token Bucket?**
- **Burst Tolerance**: If a user hasn't made requests in 5 minutes, they have a "full bucket" and can burst 10 requests at once.
- **Smoothing**: Prevents edge cases where a user sends 5 requests at 00:59 and 5 more at 01:01.

## Production Architecture

```
[User]
  ↓
[Cloudflare CDN]  ← Rate limit at edge (100 req/s per IP)
  ↓
[AWS ALB]  ← Adds X-Forwarded-For header
  ↓
[FastAPI Instance 1]  ┐
[FastAPI Instance 2]  ├→ [Redis Cluster]
[FastAPI Instance 3]  ┘    (shared rate limit state)
```

## Citations
1. **Token Bucket**: [Wikipedia](https://en.wikipedia.org/wiki/Token_bucket) - Algorithm explanation.
2. **Cloudflare Headers**: [CF Docs](https://developers.cloudflare.com/fundamentals/reference/http-request-headers/) - `CF-Connecting-IP`.
3. **SlowAPI Source**: [GitHub](https://github.com/laurentS/slowapi) - How it uses Redis.

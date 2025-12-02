# Module 04: Data Structures & Performance Deep Dive

**"Low Latency at Scale"**

We targeted < 200ms latency in Module 00. Here is how we achieve it using Data Structures.

## 1. Indexes (B-Trees)
*   **Problem**: Scanning 10M users takes 5 seconds (O(n)).
*   **Solution**: B-Tree Index reduces lookup to O(log n).

## 2. Before & After: Query Optimization

### ❌ Before: Collection Scan (Slow)
*No Index*

```python
# ❌ BAD: Searching on unindexed field
# Query: Find user by email
user = await db.users.find_one({"email": "alex@example.com"})
```
*   **Impact**:
    *   **Time Complexity**: O(n).
    *   **Latency**: 5 seconds for 10M records.
    *   **CPU**: 100% usage scanning disk.

### ✅ After: Index Scan (Fast)
*With Index*

```python
# ✅ GOOD: Create index first
await db.users.create_index("email", unique=True)

# Query uses B-Tree
user = await db.users.find_one({"email": "alex@example.com"})
```
*   **Impact**:
    *   **Time Complexity**: O(log n).
    *   **Latency**: < 5ms.
    *   **CPU**: Negligible.

---

## 3. Caching (Redis)
*   **Problem**: Database is fast (5ms), but we want super fast (0.5ms).
*   **Solution**: In-memory Hash Map (Redis).

### ✅ After: Caching Pattern

```python
# Check Cache (O(1))
cached_user = await redis.get(f"user:{user_id}")
if cached_user:
    return json.loads(cached_user)

# DB Fallback (O(log n))
user = await db.users.find_one({"_id": user_id})
await redis.set(f"user:{user_id}", json.dumps(user), ex=300) # TTL 5 min
return user
```

---

## ⏭️ Next Step
We have designed the system, secured it, and optimized it.
Now, **Implement the LLD** in the `user-service/` directory!

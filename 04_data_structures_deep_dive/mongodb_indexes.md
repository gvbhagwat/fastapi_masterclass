# MongoDB Indexes: Deep Dive

## Why Indexes Matter

**Without Index**:
```javascript
// Query: Find user by email
db.users.find({"email": "user@example.com"})

// MongoDB scans EVERY document (O(n))
// 1M users = 1M document reads = ~500ms
```

**With Index**:
```javascript
// Create index
db.users.createIndex({"email": 1})

// Same query now uses B-Tree (O(log n))
// 1M users = ~20 comparisons = ~5ms
```

**100x faster!**

---

## B-Tree Internals (How It Works)

MongoDB uses **B-Trees** for indexes (same as Postgres, MySQL).

### Structure

```
                [Email: m]
               /          \
        [Email: f]      [Email: s]
       /    |    \      /    |    \
     [a-e] [f-l] [m-r] [s-z] ...
```

**Properties**:
- Self-balancing tree
- Each node has multiple keys (not just 2 like binary tree)
- Sorted order (allows range queries!)

### Lookup Time Complexity

```
Tree height = log_b(n)  where b = branching factor (~100 for MongoDB)

1,000 docs:     log_100(1000) = 2 levels
1,000,000 docs: log_100(1M) = 3 levels
1,000,000,000:  log_100(1B) = 5 levels
```

**Key Insight**: Even with 1 BILLION documents, only 5 disk reads!

---

## Index Types

### 1. Single Field Index

```python
# Create index
await db.users.create_index("email", unique=True)

# Optimizes
await db.users.find_one({"email": "user@example.com"})  # O(log n)

# Does NOT optimize
await db.users.find_one({"name": "John"})  # Still O(n)!
```

**When to Use**: Most common queries filter by one field.

### 2. Compound Index

```python
# Create compound index (order matters!)
await db.leads.create_index([("assigned_to", 1), ("status", 1)])

# Optimizes (uses index fully)
await db.leads.find({"assigned_to": user_id, "status": "new"})  # O(log n)

# Partial optimization (uses only assigned_to part)
await db.leads.find({"assigned_to": user_id})  # O(log n)

# Does NOT optimize (index prefix doesn't match)
await db.leads.find({"status": "new"})  # O(n) - COLLSCAN!
```

**Index Prefix Rule**:
- Compound index (A, B, C) can be used for:
  - ✅ (A)
  - ✅ (A, B)
  - ✅ (A, B, C)
  - ❌ (B)
  - ❌ (C)
  - ❌ (B, C)

**Interview Question**: "Why does order matter in compound indexes?"
**Answer**: B-Tree is sorted by first field, then second, then third (like phonebook: LastName → FirstName).

### 3. TTL Index (Time-To-Live)

```python
# Auto-delete documents after 30 days
await db.user_events.create_index("created_at", expireAfterSeconds=2592000)

# MongoDB background thread deletes expired docs
# No manual cleanup needed!
```

**Use Cases**:
- Session data (expire after 1 hour)
- Analytics events (keep 90 days)
- Rate limiting buckets (expire after window)

**How It Works**:
- Background thread runs every 60 seconds
- Deletes docs where `created_at + expireAfterSeconds < now()`

### 4. Sparse Index

```python
# Only index documents that HAVE the field
await db.users.create_index("referral_code", sparse=True)

# Without sparse: 1M users × 100 bytes = 100MB index
# With sparse: 10K users with referral × 100 bytes = 1MB index
```

**Use Case**: Optional fields with low cardinality.

### 5. Partial Index

```python
# Only index active users
await db.users.create_index(
    "email",
    partialFilterExpression={"is_active": True}
)

# Query that USES index
await db.users.find({"email": "...", "is_active": True})  # O(log n)

# Query that DOESN'T use index
await db.users.find({"email": "..."})  # O(n)
```

**Use Case**: Drastically reduce index size when you mostly query a subset.

---

## Query Performance Analysis

### EXPLAIN Command

```python
# Get query execution plan
explain = await db.users.find({"email": "user@example.com"}).explain()

# Look for these keys:
# "stage": "IXSCAN" → Good! Using index
# "stage": "COLLSCAN" → Bad! Full collection scan
```

**Example Output**:
```json
{
  "queryPlanner": {
    "winningPlan": {
      "stage": "FETCH",
      "inputStage": {
        "stage": "IXSCAN",  // ← Using index!
        "indexName": "email_1",
        "keysExamined": 1,  // ← Scanned 1 index entry
        "docsExamined": 1   // ← Scanned 1 document
      }
    }
  },
  "executionStats": {
    "executionTimeMillis": 2  // ← 2ms (fast!)
  }
}
```

### Red Flags

❌ **COLLSCAN**: Full collection scan (no index used)
❌ **keysExamined >> nReturned**: Index is not selective
❌ **docsExamined >> nReturned**: Index doesn't cover query

---

## When Indexes Hurt

### 1. Write-Heavy Workloads

Every index slows down writes:
- INSERT: Update all indexes (~2x slower per index)
- UPDATE: If indexed field changes, update index
- DELETE: Remove from all indexes

**Rule of Thumb**: Max 5-10 indexes per collection.

### 2. Low Cardinality Fields

```python
# ❌ BAD: Index on boolean (only 2 values!)
await db.users.create_index("is_active")

# Index doesn't help much:
# - 90% true → Scan 90% of collection anyway
# - MongoDB might ignore index (COLLSCAN faster!)
```

**Exception**: Combine with high-cardinality field in compound index.

### 3. Small Collections

```python
# < 1000 documents? Index overhead not worth it
# MongoDB loads entire collection in RAM anyway
```

---

## Index Strategies (Best Practices)

### 1. Equality, Sort, Range (ESR Rule)

When creating compound index, order by:
1. **Equality**: Fields in WHERE with `=`
2. **Sort**: Fields in ORDER BY
3. **Range**: Fields in WHERE with `>, <, IN`

```python
# Query
db.leads.find(
    {"status": "new", "created_at": {"$gt": last_week}}
).sort("priority")

# Optimal index (ESR order)
db.leads.create_index([
    ("status", 1),      # 1. Equality
    ("priority", -1),   # 2. Sort (descending!)
    ("created_at", 1)   # 3. Range
])
```

### 2. Use Covered Queries

```python
# Query requests ONLY indexed fields
result = await db.users.find(
    {"email": "..."},
    {"_id": 1, "email": 1}  # Only return indexed fields
)

# MongoDB reads index ONLY (doesn't touch document)
# "stage": "IXSCAN" (no FETCH stage)
```

### 3. Monitor Index Usage

```python
# Get index stats
stats = await db.users.index_stats()

# Look for:
# - "ops": 0 → Unused index (delete it!)
# - "since": <recent> → Newly created (monitor performance)
```

---

## MongoDB vs Other Databases

| Database | Index Type | Notes |
|:---------|:-----------|:------|
| **MongoDB** | B-Tree | Default for all indexes |
| **Postgres** | B-Tree, Hash, GiST, GIN | More types, but B-Tree most common |
| **Redis** | Skip List (Sorted Sets) | O(log n) insert/delete |
| **Elasticsearch** | Inverted Index | Optimized for full-text search |

---

## Interview Questions

### Q1: "Why is my MongoDB query slow?"

**Answer Checklist**:
1. Run `explain()` - Check for COLLSCAN
2. Add index on filter fields
3. Verify index is used (IXSCAN)
4. Check if index is selective (keysExamined ≈ nReturned)

### Q2: "What's the difference between index on (A, B) vs (B, A)?"

**Answer**:
- (A, B): Sorted by A first, then B
- Can optimize: WHERE A=x, WHERE A=x AND B=y
- Cannot optimize: WHERE B=y

### Q3: "How do you optimize a query with OR?"

**Answer**:
```python
# ❌ No single index can help
db.users.find({"$or": [{"email": "..."}, {"phone": "..."}]})

# ✅ Create indexes on both fields
db.users.create_index("email")
db.users.create_index("phone")

# MongoDB uses index intersection
```

---

## Practical Example: User Service

```python
# Standard indexes for User Service
async def create_indexes(db):
    # 1. Email (login queries, unique)
    await db.users.create_index("email", unique=True)
    
    # 2. Role + Active status (admin dashboard)
    await db.users.create_index([("role", 1), ("is_active", 1)])
    
    # 3. Events: User timeline (compound for efficient queries)
    await db.user_events.create_index([("user_id", 1), ("created_at", -1)])
    
    # 4. Events: Analytics (event type aggregations)
    await db.user_events.create_index([("event_type", 1), ("created_at", -1)])
    
    # 5. Events: Auto-cleanup (TTL index)
    await db.user_events.create_index("created_at", expireAfterSeconds=2592000)
```

---

## Citations

1. **MongoDB Index Documentation**: [Docs](https://www.mongodb.com/docs/manual/indexes/)
2. **B-Tree Visualization**: [cs.usfca.edu](https://www.cs.usfca.edu/~galles/visualization/BTree.html)
3. **ESR Rule**: [Use the Index, Luke!](https://use-the-index-luke.com/)

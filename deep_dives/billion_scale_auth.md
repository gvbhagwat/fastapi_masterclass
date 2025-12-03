# Deep Dive: Billion-Scale Authentication & RBAC

**"How does Meta/Google handle 3 billion users?"**

Designing for 1,000 users is easy. Designing for 1,000,000,000 users requires fundamentally different data structures and architectures.

## 1. The Latency Problem

### Current Implementation (The Bottleneck)
In our current `user-service`, the login flow looks like this:

1.  **Request**: `POST /login`
2.  **DB Lookup**: Find user by email (~5ms)
3.  **Password Hash**: `bcrypt.verify(password, hash)` (**~100ms**)
4.  **Token Gen**: Create JWT (~1ms)

**Total Latency**: ~106ms per request.

**The Hidden Killer**: `bcrypt` is **CPU-bound**.
If you run this in a standard Python `async` event loop without `run_in_threadpool`, **it blocks the entire loop**.
*   1 request = 100ms
*   10 concurrent requests = 1000ms (Serial execution!)
*   **Result**: At 100 concurrent users, the system freezes.

### The Billion-Scale Requirement
*   **Users**: 3 Billion
*   **Daily Active Users (DAU)**: 2 Billion
*   **Login Requests**: ~500k requests/second (peak)
*   **Target Latency**: < 50ms (p99)

---

## 2. Architecture for Billions

To handle this scale, we need **Bloom Filters**, **Caching**, and **Sharding**.

### 2.1 Bloom Filters (The "Do Not Call DB" Layer)
A Bloom Filter is a probabilistic data structure that tells you if an element is **"Possibly in set"** or **"Definitely NOT in set"**.

*   **Why?**: 10% of login attempts are for invalid emails (typos, bots). We don't want to hit the database for these.
*   **How**:
    1.  Load all valid emails into a Bloom Filter (in-memory).
    2.  On `POST /login`: Check Bloom Filter.
    3.  If "Definitely NOT": Return 401 immediately (**0ms DB load**).
    4.  If "Possibly": Check Cache/DB.

### 2.2 Caching Strategy (The "Hot User" Layer)
*   **Pareto Principle**: 20% of users generate 80% of logins.
*   **Strategy**: Cache the `hashed_password` and `salt` in Redis.
*   **Flow**:
    1.  Check Redis: `GET user:{email}` (~1ms).
    2.  If Hit: Verify password using cached hash.
    3.  If Miss: Fetch from DB (Sharded) -> Store in Redis.

### 2.3 Sharding (The "Infinite Scale" Layer)
A single MongoDB instance cannot hold 3 billion users.
*   **Shard Key**: `user_id` (Uniform distribution).
*   **Routing**: Consistent Hashing to map `user_id` to `Shard-N`.

---

## 3. High-Scale RBAC (Zanzibar Style)

Role-Based Access Control (RBAC) must resolve in milliseconds.

### The Problem with Standard RBAC
*   **Query**: "Can User A view Document B?"
*   **SQL**: `SELECT * FROM permissions WHERE user=A AND doc=B` (Slow joins).

### The Solution: Relationship-Based Access Control (ReBAC)
Inspired by **Google Zanzibar** (used for YouTube, Drive, Maps).

*   **Concept**: Store relationships as tuples: `(User:A, relation:viewer, Object:DocB)`.
*   **Graph Traversal**: To check permission, traverse the graph.
*   **Optimization**:
    *   **Leopard Indexing**: Flatten group memberships (e.g., "User A is in Group G" + "Group G can view Doc B" -> "User A can view Doc B").
    *   **Zookies**: Consistency tokens to ensure you don't see stale permissions.

---

## 4. System Diagram: The Billion-User Login

```mermaid
flowchart TD
    Client["Client"]
    LB["Load Balancer"]
    
    subgraph "Edge Layer"
        BF["Bloom Filter Service"]
        Cache["Redis Cluster (Hot Users)"]
    end
    
    subgraph "Auth Service"
        Worker["Auth Worker (C++ Optimized)"]
    end
    
    subgraph "Data Layer (Sharded)"
        Shard1[("DB Shard 1")]
        Shard2[("DB Shard 2")]
        Shard3[("DB Shard 3")]
    end
    
    Client --> LB
    LB --> BF
    
    BF -- "Definitely NOT" --> Client
    BF -- "Possibly" --> Cache
    
    Cache -- "Hit" --> Worker
    Cache -- "Miss" --> Shard1
    
    Worker -- "Verify Hash" --> Client
```

---

## 5. Latency Math: Current vs. Billion Scale

| Step | Current (Monolith) | Billion Scale (Optimized) |
|:---|:---|:---|
| **Username Check** | DB Query (5ms) | Bloom Filter (0.05ms) |
| **Fetch Data** | DB Query (5ms) | Redis Cache (1ms) |
| **Password Hash** | Python bcrypt (100ms) | Optimized C++/FPGA (10ms) |
| **RBAC Check** | DB Join (10ms) | In-Memory Graph (0.5ms) |
| **Total Latency** | **~120ms** | **~12ms** |

## 6. Key Takeaways for Interview
1.  **Bloom Filters** save DB IOPS by rejecting invalid users early.
2.  **Bcrypt is CPU bound**: Offload it to dedicated workers or hardware at scale.
3.  **Sharding** is mandatory for storage > 1TB.
4.  **Zanzibar** is the gold standard for high-scale authorization.

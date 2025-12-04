# Zanzibar Explained: Google's Authorization System

**"How does Google decide if you can view a YouTube video?"**

Zanzibar is Google's internal authorization system, used across Gmail, Drive, YouTube, Calendar, and more. It handles **trillions** of authorization checks per day.

---

## 1. What Problem Does Zanzibar Solve?

Traditional RBAC (Role-Based Access Control) breaks down when you need to answer questions like:
*   "Can Alice view Document #123?" (She's not an admin, but she's in the `editors` group for that doc)
*   "Can Bob comment on this YouTube video?" (The video owner allows comments, and Bob is subscribed)

**The Problem**: Permissions are **contextual** and **relationship-based**, not just role-based.

---

## 2. The Core Concept: Relation Tuples

Zanzibar stores permissions as **tuples** in the format:
```
(object, relation, subject)
```

### Examples
```
(doc:readme, owner, user:alice)
(doc:readme, viewer, user:bob)
(doc:readme, viewer, group:engineers)
(group:engineers, member, user:charlie)
```

**Translation**:
*   Alice **owns** `doc:readme`.
*   Bob can **view** `doc:readme`.
*   The `engineers` group can **view** `doc:readme`.
*   Charlie is a **member** of `engineers`.

---

## 3. How Authorization Works (Graph Traversal)

**Query**: "Can Charlie view `doc:readme`?"

**Zanzibar's Logic**:
1.  Check: Is there a tuple `(doc:readme, viewer, user:charlie)`? **No**.
2.  Check: Is Charlie in any group that can view? 
    *   Find: `(doc:readme, viewer, group:engineers)`.
    *   Find: `(group:engineers, member, user:charlie)`.
3.  **Result**: Yes, Charlie can view (via group membership).

This is **ReBAC** (Relationship-Based Access Control).

---

## 4. The Architecture

```mermaid
flowchart TB
    App["Your App"]
    Zanzibar["Zanzibar Service"]
    TupleStore[("Tuple Store (Spanner)")]
    
    App -- "Check(user:alice, view, doc:123)" --> Zanzibar
    Zanzibar -- "Query Tuples" --> TupleStore
    TupleStore -- "Return Relationships" --> Zanzibar
    Zanzibar -- "Traverse Graph" --> Zanzibar
    Zanzibar -- "Return: ALLOW/DENY" --> App
```

**Key Components**:
1.  **Tuple Store**: A globally distributed database (Google uses Spanner). Stores all relationships.
2.  **Authorization Engine**: Traverses the graph to resolve permissions.
3.  **Consistency**: Uses "Zookies" (snapshot tokens) to ensure you don't see stale permissions.

---

## 5. Practical Implementations (Open Source)

Google's Zanzibar is **internal**, but there are open-source alternatives:

### 5.1 **SpiceDB** (Recommended)
*   **By**: AuthZed (YC-backed startup).
*   **Language**: Go.
*   **Database**: PostgreSQL or CockroachDB.
*   **SDK**: Python, Go, Node.js, Java.
*   **Hosting**: Self-hosted or AuthZed Cloud (SaaS).

**Example Usage**:
```python
from authzed.api.v1 import Client

client = Client("grpc.authzed.com:443", "your_token")

# Write a relationship
client.WriteRelationships([
    ("document:readme", "viewer", "user:alice")
])

# Check permission
result = client.CheckPermission(
    resource="document:readme",
    permission="view",
    subject="user:alice"
)
print(result.permissionship)  # PERMISSIONSHIP_HAS_PERMISSION
```

### 5.2 **Ory Keto**
*   **By**: Ory (Open Source).
*   **Language**: Go.
*   **Database**: PostgreSQL, MySQL.
*   **SDK**: REST API (language-agnostic).
*   **Hosting**: Self-hosted or Ory Cloud.

### 5.3 **OpenFGA** (Fine-Grained Authorization)
*   **By**: Auth0 (Okta).
*   **Language**: Go.
*   **Database**: PostgreSQL, MySQL.
*   **SDK**: Python, Node.js, Go.
*   **Hosting**: Self-hosted.

---

## 6. When Should You Use Zanzibar?

| Use Case | Use Zanzibar? |
|:---|:---|
| Simple RBAC (3-5 roles) | ❌ No. Overkill. |
| Multi-tenant SaaS (Org-level permissions) | ✅ Yes. |
| Document sharing (Google Docs style) | ✅ Yes. |
| Social network (Friend-of-friend permissions) | ✅ Yes. |
| Billion-scale authorization | ✅ Yes. |

---

## 7. Migration Strategy (From Our CRM)

If we wanted to migrate our CRM to SpiceDB:

### Step 1: Define Schema
```yaml
# schema.yaml
definition user {}

definition lead {
  relation owner: user
  relation viewer: user
  
  permission view = viewer + owner
  permission edit = owner
}
```

### Step 2: Write Tuples
```python
# On Lead creation
spicedb.write_relationships([
    ("lead:123", "owner", "user:alice"),
    ("lead:123", "viewer", "user:bob")
])
```

### Step 3: Check Permissions
```python
# In FastAPI dependency
async def require_lead_access(lead_id: str, user_id: str):
    result = await spicedb.check_permission(
        resource=f"lead:{lead_id}",
        permission="view",
        subject=f"user:{user_id}"
    )
    if not result.allowed:
        raise HTTPException(403, "Forbidden")
```

---

## 8. Cost Analysis

**SpiceDB (Self-Hosted)**:
*   **Infrastructure**: ~$100/month (Kubernetes cluster + PostgreSQL).
*   **Latency**: ~10-50ms per check (depends on graph depth).

**AuthZed Cloud (SaaS)**:
*   **Pricing**: $0.01 per 1000 checks. (10M checks = $100/month).

---

## 9. Key Takeaways

1.  **Zanzibar is a pattern**, not a product. You implement it using tools like SpiceDB.
2.  **It's for complex permissions**. If you just need "Admin vs User", stick with RBAC in your DB.
3.  **It's battle-tested**. Google uses it for billions of users.
4.  **Migration is gradual**. You can run RBAC and Zanzibar in parallel during transition.

---

## 📚 References
*   **Original Paper**: [Google Zanzibar (2019)](https://research.google/pubs/pub48190/)
*   **SpiceDB Docs**: [authzed.com/docs](https://authzed.com/docs)
*   **OpenFGA**: [openfga.dev](https://openfga.dev)

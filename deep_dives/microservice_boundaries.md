# Deep Dive: Microservice Boundaries

## The Fundamental Question

**When should you split a service?**

At Amazon, the rule is: **"Team Ownership"**.
> If a team can own a service end-to-end (build, deploy, monitor, on-call), it's a good boundary.

## Anti-Pattern: Splitting Too Early

### Bad Code (Over-Engineering)
```
user-profile-service      ← Handles name, email
user-preferences-service  ← Handles theme, language
user-settings-service     ← Handles notifications
```

**Why is this bad?**
1. **Network Overhead**: Getting a user now requires 3 HTTP calls.
2. **Distributed Transactions**: Updating a user requires a Saga (complex).
3. **Operational Burden**: 3 services to deploy, monitor, and debug.

**Better Approach**: One **User Service** with logical modules inside.

```python
# user-service/
├── profile/
│   ├── routes.py  # GET /users/{id}
│   └── models.py
├── preferences/
│   ├── routes.py  # PUT /users/{id}/preferences
│   └── models.py
└── main.py  # Single FastAPI app
```

## Good Boundaries

### 1. Different Scalability Requirements

**Example**: Notification Service
- **Lead Service**: 10 QPS
- **Notification Service**: 1000 QPS (10 emails per lead)

**Split Reason**: You need to scale them independently.

```python
# lead-service: 2 replicas (small EC2)
# notification-service: 20 replicas (medium EC2)
```

### 2. Different Technology Needs

**Example**: Analytics Service
- **Lead Service**: FastAPI + Postgres (OLTP - transactional)
- **Analytics Service**: Python + Pandas + ClickHouse (OLAP - analytical)

**Split Reason**: ClickHouse is optimized for aggregations, not for CRUD.

### 3. Different Teams

**Example**: Payment Service
- **Owned by**: Finance team (PCI compliance, audits)
- **SLA**: 99.99% uptime

**Split Reason**: Different teams, different SLAs, different compliance requirements.

### 4. Data Privacy / Security

**Example**: User Service
- **Contains**: Password hashes, SSN (PII)
- **Access**: Only internal services

**Split Reason**: You can apply stricter network rules (no public internet).

## The Decision Tree

```mermaid
graph TD
    Start[Should I split this into a microservice?]
    Start --> Q1{Different scaling needs?}
    Q1 -->|Yes| Split[✅ Split]
    Q1 -->|No| Q2{Different team ownership?}
    Q2 -->|Yes| Split
    Q2 -->|No| Q3{Different tech stack needed?}
    Q3 -->|Yes| Split
    Q3 -->|No| Q4{Security/Compliance boundary?}
    Q4 -->|Yes| Split
    Q4 -->|No| Modular[❌ Keep as module in monolith]
```

## Real-World Example: Amazon Retail

### Microservices:
1. **Product Catalog Service**: Owns product data (name, price, images)
2. **Inventory Service**: Owns stock levels
3. **Pricing Service**: Owns dynamic pricing (Black Friday sales)
4. **Recommendation Service**: ML-based product recommendations
5. **Order Service**: Handles checkout
6. **Payment Service**: Processes credit cards
7. **Shipping Service**: Tracks packages

### Why these boundaries?
| Service | Reason |
|:--------|:-------|
| Product Catalog | High read traffic (cached at CDN) |
| Inventory | Real-time updates, different DB (DynamoDB) |
| Pricing | ML model (Python), separate team |
| Payment | PCI compliance, separate security zone |
| Shipping | Integrates with FedEx/UPS APIs |

## The Communication Matrix

Once you have microservices, you need to decide **how they talk**.

### Synchronous (REST/gRPC)
**When to use**: Read operations, user-facing APIs.

```python
# Lead Service calls User Service synchronously
async def assign_lead(lead_id: str, user_id: str):
    # ✅ Validate user exists (synchronous call)
    user = await http_client.get(f"http://user-service:8001/users/{user_id}")
    if not user:
        raise ValueError("User not found")
    
    # Update lead
    await db.leads.update_one({"_id": lead_id}, {"$set": {"owner": user_id}})
```

**Problem**: If User Service is down, Lead assignment fails (tight coupling).

### Asynchronous (Kafka/SQS)
**When to use**: Write operations, background tasks.

```python
# Lead Service publishes event (fire-and-forget)
async def assign_lead(lead_id: str, user_id: str):
    # Update lead
    await db.leads.update_one({"_id": lead_id}, {"$set": {"owner": user_id}})
    
    # ✅ Publish event asynchronously
    await kafka.send("lead-events", {
        "type": "LeadAssigned",
        "lead_id": lead_id,
        "user_id": user_id
    })
    # We don't wait for Notification Service to process it
```

**Benefit**: Notification Service can be down, Lead assignment still works.

## The Netflix Pattern: Hystrix Circuit Breaker

**Problem**: User Service is slow (500ms). Lead Service times out waiting for it.

**Solution**: Circuit Breaker.

```python
from circuitbreaker import circuit

@circuit(failure_threshold=5, recovery_timeout=60)
async def get_user(user_id: str):
    # If this fails 5 times, the circuit "opens"
    # and we return a cached/default response instead of calling the service
    return await http_client.get(f"http://user-service:8001/users/{user_id}")

async def assign_lead(lead_id: str, user_id: str):
    try:
        user = await get_user(user_id)
    except CircuitBreakerOpen:
        # ✅ Fallback: Check local cache or skip validation
        user = await cache.get(f"user:{user_id}")
```

## Summary: When to Split?

| Factor | Monolith | Microservices |
|:-------|:---------|:--------------|
| Team Size | 1-5 people | 10+ people (multiple teams) |
| Scale | < 100 QPS | > 1000 QPS (need independent scaling) |
| Deployment Frequency | Weekly | Multiple times per day |
| Complexity Tolerance | Low (startup) | High (mature company) |

## Citations
1. **Microservices Boundaries**: [Sam Newman: Monolith to Microservices](https://samnewman.io/books/monolith-to-microservices/) - "How to split a monolith".
2. **Circuit Breaker**: [Martin Fowler](https://martinfowler.com/bliki/CircuitBreaker.html) - The pattern.
3. **Amazon's Architecture**: [All Things Distributed](https://www.allthingsdistributed.com/) - Werner Vogels' blog on Amazon's distributed systems.

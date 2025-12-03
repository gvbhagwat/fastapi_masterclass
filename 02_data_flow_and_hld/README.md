# Module 02: Data Flow & High-Level Design (HLD)

**"How does data move? How do components connect?"**

## 1. Data Flow (Optional but Helpful)
*Trace the path of a request.*

### Scenario: User Registration
1.  **Client** sends `POST /register` to **API Gateway**.
2.  **Gateway** forwards to **User Service**.
3.  **User Service** hashes password (CPU intensive).
4.  **User Service** saves to **MongoDB**.
5.  **User Service** publishes `UserCreated` event to **Kafka**.
6.  **Notification Service** consumes event -> Sends Welcome Email.

### Scenario: Lead Assignment
1.  **Manager** sends `POST /leads` to **Lead Service**.
2.  **Lead Service** saves Lead to **MongoDB**.
3.  **Lead Service** publishes `LeadAssigned` event to **Kafka**.
4.  **Notification Service** consumes event -> Emails Sales Person.

---

## 2. High-Level Design (HLD)

```mermaid
flowchart TB
    Client["Client: Web/Mobile"]
    AG["API Gateway"]
    
    Client --> AG
    
    subgraph "User Context"
        US["User Service"]
        UDB[("Mongo: Users")]
        Redis[("Redis: Auth")]
    end
    
    subgraph "Lead Context"
        LS["Lead Service"]
        LDB[("Mongo: Leads")]
    end
    
    subgraph "Async / Background"
        Kafka["Apache Kafka"]
        NS["Notification Service"]
        Email["SMTP Provider"]
    end
    
    AG --> US
    AG --> LS
    
    US --> UDB
    US --> Redis
    US -->|Publish| Kafka
    
    LS --> LDB
    LS -->|Publish| Kafka
    
    Kafka -->|Subscribe| NS
    NS --> Email
```

---

## 3. Before & After: Architecture Evolution

### ❌ Before: Monolithic & Synchronous
*Everything in one process, blocking calls.*

```python
# Monolith Controller
def register_user(data):
    db.users.insert(data)
    email_client.send_welcome_email(data['email']) # BLOCKING! 2 seconds
    return "Success"
```
*   **Impact**:
    *   **High Latency**: User waits for email to send.
    *   **Fragile**: If email provider is down, registration fails.

### ✅ After: Microservices & Async
*Decoupled, Event-Driven.*

```python
# User Service
async def register_user(data):
    await db.users.insert(data)
    await kafka_producer.send("user_events", {"type": "created", "data": data}) # Non-blocking! 5ms
    return "Success"

# Notification Service (Separate Process)
async def consume_events():
    async for msg in kafka_consumer:
        await email_client.send_welcome_email(msg['data']['email'])
```
*   **Impact**:
    *   **Low Latency**: Registration is instant.
    *   **Resilient**: If email is down, Kafka retries later. Registration succeeds.

---

## ⏭️ Next Step
Now that we have the architecture, let's deep dive into critical components.
Go to **[Module 03: Security Deep Dive](../03_security_deep_dive/README.md)**.

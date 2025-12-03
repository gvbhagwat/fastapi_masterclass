# Module 00: Problem Statement & Requirements

**"The system should be..."**

Every system design interview starts here. You must clarify WHAT you are building before you build it.

## 1. Problem Statement

**Design a Scalable CRM (Customer Relationship Management) System.**

**Context**:
We are building a CRM for a sales team. The system needs to handle user management (auth), lead tracking, and notifications. It must be scalable to support 10M+ users and provide low-latency access for sales agents.

---

## 2. Functional Requirements (FR)
*What the system DOES.*

1.  **User Management**:
    *   Users can register and login.
    *   Users have roles (Admin, Sales Manager, Sales Person).
    *   Authentication via JWT.

2.  **Lead Management**:
    *   Sales agents can create and view leads.
    *   Leads are assigned to specific agents.
    *   Admins can view all leads.

3.  **Notifications**:
    *   System sends email when a lead is assigned.
    *   System logs all activities for audit.

---

## 3. Non-Functional Requirements (NFR)
*Quality of the system (Scalability, Reliability, Performance).*

1.  **Availability**:
    *   **Target**: 99.9% uptime.
    *   **Strategy**: Prioritize availability over strong consistency (Eventual Consistency for notifications).
    *   *Note*: "The system should be highly available, prioritizing availability over consistency (like Twitter)."

2.  **Scalability**:
    *   **Target**: Support 10M+ Daily Active Users (DAU) in future.
    *   **Strategy**: Microservices architecture, horizontal scaling.

3.  **Latency**:
    *   **Target**: < 200ms for 99th percentile (p99).
    *   **Strategy**: Caching (Redis), Async processing (Kafka), Indexes.

4.  **Security**:
    *   **Target**: OWASP Top 10 compliance.
    *   **Strategy**: RBAC, Encryption at rest/transit.

---

## 4. Latency Reference (Back of Envelope)

*Memorize these numbers for estimation!*

| Operation | Time | Note |
|:---|:---|:---|
| L1 Cache Ref | 0.5 ns | |
| Mutex Lock | 100 ns | |
| Main Memory Ref | 100 ns | |
| **Read 1MB from Memory** | **0.25 ms** | Fast! |
| **Read 1MB from SSD** | **1 ms** | 4x Memory |
| Disk Seek | 10 ms | Slow |
| **Read 1MB from Disk** | **20 ms** | 20x SSD, 80x Memory |
| Packet CA -> Netherlands | 150 ms | Network is slow |

**Key Takeaway**: SSDs are super fast. Network calls are expensive. Avoid disk seeks.

---

## 5. Capacity Estimation (Rough)

*   **Traffic**: 10M DAU * 10 requests = 100M req/day.
*   **QPS**: 100M / 86400 ≈ 1200 QPS. Peak ≈ 5000 QPS.
*   **Storage**: 10M users * 1KB = 10GB (User DB). Leads grow faster.

---

## 📚 References & Citations
*   **Latency Numbers**: [Jeff Dean's Latency Numbers](https://gist.github.com/jboner/2841832) - The original source for "Back of the Envelope" math.
*   **CAP Theorem**: [Brewer's CAP Theorem](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/) - Understanding Availability vs Consistency.
*   **System Design Primer**: [GitHub Repo](https://github.com/donnemartin/system-design-primer) - Great resource for NFR definitions.

---

## ⏭️ Next Step
Now that we know *WHAT* to build, let's define *WHO* (Entities) and *HOW* (API).
Go to **[Module 01: Core Entities & API](../01_entities_and_api/README.md)**.

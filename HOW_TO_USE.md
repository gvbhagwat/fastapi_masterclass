# 📖 How to Use This Course

**Goal**: Go from "System Design Interview" to "Production Code".

## The Learning Path

### Phase 1: The Interview (Modules 00-02)
*Simulates the first 20 minutes of a System Design Interview.*

1.  **Start with [Module 00](./00_problem_and_requirements/README.md)**.
    *   **Action**: Read the Problem Statement. Memorize the Latency numbers.
    *   **Goal**: Learn to ask "What are the constraints?" before coding.

2.  **Move to [Module 01](./01_entities_and_api/README.md)**.
    *   **Action**: Define the Entities (User, Lead) and API.
    *   **Goal**: Learn to design clean, resource-oriented APIs.

3.  **Visualize in [Module 02](./02_data_flow_and_hld/README.md)**.
    *   **Action**: Trace the "User Registration" flow.
    *   **Goal**: Understand how Microservices, Kafka, and DBs connect.

### Phase 2: The Deep Dives (Modules 03-04)
*Simulates the "Deep Dive" section of the interview.*

4.  **Secure it in [Module 03](./03_security_deep_dive/README.md)**.
    *   **Action**: Study the "Before/After" security examples.
    *   **Goal**: Learn RBAC and how to prevent IDOR.

5.  **Optimize it in [Module 04](./04_data_structures_deep_dive/README.md)**.
    *   **Action**: Study the "Before/After" performance examples.
    *   **Goal**: Learn why B-Trees and Redis are essential.

### Phase 3: The Implementation (User Service)
*The "Take-home Assignment" or "LLD Round".*

6.  **Build the [User Service](./user-service/README.md)**.
    *   **Action**: Open the `user-service/` folder.
    *   **Goal**: Implement the `TODO` sections in the code.
    *   **Run**: `docker-compose up` to see it all in action.

---

## 💡 Pro Tips
*   **Don't skip Module 00**. If you get the requirements wrong, the code doesn't matter.
*   **Focus on "Before/After"**. The difference between a Junior and Senior engineer is knowing *why* the "After" version is better.
*   **Use the Deep Dives**. The `deep_dives/` folder contains extra articles on specific topics like "Mongo vs Postgres".

## 🛠️ Prerequisites
*   Docker & Docker Compose
*   Python 3.10+
*   Basic understanding of REST APIs

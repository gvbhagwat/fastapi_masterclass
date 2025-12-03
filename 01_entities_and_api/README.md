# Module 01: Core Entities & API Interface

**"Identify Core Entities & Define the Interface"**

In the interview (2-5 minutes), list the nouns and define how the outside world interacts with them.

## 1. Core Entities
*Identify the nouns. Do not try to find all at once. Write obvious ones and move on.*

**Actors**:
*   **User**: The person logging in (Admin, Sales Agent).
*   **System**: Background processes (Notification sender).

**Resources**:
*   **Lead**: A potential customer being tracked.
*   **Event**: An audit log or activity record.

**Relationships**:
*   User *has many* Leads (Assignment).
*   User *generates* Events.

---

## 2. API Interface (System Interface)
*Define the contract. RESTful conventions.*

### User Service
| Method | Path | Description | Request Body | Response |
|:---|:---|:---|:---|:---|
| `POST` | `/api/v1/users/register` | Register new user | `{email, password, name}` | `User` (no pwd) |
| `POST` | `/api/v1/users/login` | Login | `{email, password}` | `{token}` |
| `GET` | `/api/v1/users/me` | Get profile | - | `User` |

### Lead Service
| Method | Path | Description | Request Body | Response |
|:---|:---|:---|:---|:---|
| `POST` | `/api/v1/leads` | Create lead | `{name, email, ...}` | `Lead` |
| `GET` | `/api/v1/leads` | List leads | - | `[Lead]` |
| `GET` | `/api/v1/leads/{id}` | Get lead | - | `Lead` |

### Notification Service (Internal)
*   **Input**: Kafka Topic `lead-events`
*   **Action**: Send Email

---

## 3. Before & After: Designing the API

**Scenario**: We need to fetch a user's leads.

### ❌ Before (Bad Design)
*Chatty API, Over-fetching*

```http
GET /api/v1/users/{id}  -> Returns User + ALL Leads
```
*   **Impact**:
    *   **Latency**: Huge payload if user has 1000 leads.
    *   **Coupling**: User service now depends on Lead data structure.
    *   **Failure**: If Lead DB is down, User login might fail.

### ✅ After (Good Design)
*Resource-oriented, Pagination*

```http
GET /api/v1/users/{id}      -> Returns User info only
GET /api/v1/leads?user_id={id}&page=1&limit=20
```
*   **Impact**:
    *   **Low Latency**: Small payloads.
    *   **Decoupled**: Services evolve independently.
    *   **Robust**: User service works even if Lead service is slow.

---

## 📚 References & Citations
*   **REST API Guidelines**: [Microsoft REST API Guidelines](https://github.com/microsoft/api-guidelines) - Industry standard for naming and structure.
*   **Richardson Maturity Model**: [Martin Fowler](https://martinfowler.com/articles/richardsonMaturityModel.html) - Levels of REST compliance.
*   **Google API Design**: [Google Cloud API Design Guide](https://cloud.google.com/apis/design) - Resource-oriented design principles.

---

## ⏭️ Next Step
We have the nouns and the interface. Now let's see how data moves.
Go to **[Module 02: Data Flow & HLD](../02_data_flow_and_hld/README.md)**.

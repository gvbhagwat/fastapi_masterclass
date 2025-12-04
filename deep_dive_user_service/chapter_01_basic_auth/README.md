# Chapter 1: The Foundation - Secure Auth & JWTs

**"Start with Requirements. End with Audits."**

In this chapter, we build a **Phone-First** authentication system. We define our requirements clearly, implement secure JWT auth, and ensure we track *who* did *what* and *when*.

---

## 1. Requirements

### Functional Requirements (FR)
*   **FR1 - Phone Registration**: Users must register with a valid Phone Number (E.164 format) and Password.
*   **FR2 - Roles**: Users have roles (`admin`, `sales_manager`, `sales_person`).
*   **FR3 - Dual Login**: Users can log in using *either* Phone or Email.
*   **FR4 - Auditability**: Track `created_at`, `updated_at`, and `last_login`.

### Non-Functional Requirements (NFR)
*   **NFR1 - Security**: Passwords hashed (bcrypt).
*   **NFR2 - Statelessness**: JWT Auth.
*   **NFR3 - Latency**: < 200ms login.

---

## 2. API Design (Standardized)

We follow RESTful standards, separating **Auth Actions** from **User Resources**.

### Auth Routes (`/api/v1/auth`)
| Method | Endpoint | Description |
|:---|:---|:---|
| `POST` | `/register` | Create account. |
| `POST` | `/login` | Get Access/Refresh Tokens. |

### User Routes (`/api/v1/users`)
| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/me` | Get **current** user profile (uses Token). |
| `GET` | `/{id}` | Get specific user (Admin only). |

---

## 3. Design Deep Dive: The "Purist vs Pragmatic" Debate

### 3.1 Storing Roles: Collection vs. Zanzibar
**The Pragmatic Choice (Current)**: Store `role` in `users` collection.
*   **Pros**: O(1) fetch during login. Simple to implement.
*   **Cons**: Hard to model complex permissions (e.g., "Can edit Lead #123 but not Lead #456").

**The Purist Choice (Zanzibar)**: Separate Authorization Service.
*   **Pros**: Infinite flexibility (ReBAC). Centralized policy.
*   **Cons**: High complexity. Requires graph traversal for every check.

### 3.2 Frontend Integration: The JWT Payload
When the frontend decodes the `access_token`, they see this:

```json
{
  "sub": "653a1b2c...",       // User ID
  "role": "sales_manager",    // Role (Embedded!)
  "exp": 1698400000,          // Expiry
  "type": "access"
}
```
**Benefit**: The frontend can immediately hide/show UI elements (e.g., "Admin Settings") *without* making an extra API call.

### 3.3 Refactoring Cost: Moving to Zanzibar Later
**Verdict**: **Medium-High Effort**.
If we switch to Zanzibar later, we would:
1.  **Dual Write**: Write roles to both Mongo and Zanzibar.
2.  **Backfill**: Script to migrate existing roles to Zanzibar tuples.
3.  **Switch Reads**: Update `get_current_user` to check Zanzibar instead of the JWT role.
4.  **Deprecate**: Remove `role` from Mongo.

### 3.4 REST Standards: Resource vs. Action
*   **Resources (Nouns)**: `/users`, `/leads`. Use standard verbs (`GET`, `POST`, `PUT`, `DELETE`).
*   **Actions (Verbs)**: `/login`, `/register`. These are **RPC-style** actions that don't map cleanly to a CRUD resource.
    *   *Standard*: Group them under a controller like `/auth` or use a sub-resource like `/users/{id}/activate`.
    *   *Our Choice*: `/auth/login` is the industry standard for OAuth/OIDC flows.

---

## 4. Sequence Diagram: JWT Flow

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant DB

    Client->>API: POST /auth/login
    API->>DB: Find User (Phone/Email)
    DB-->>API: Return User {id, role, hash}
    API->>API: Verify Password
    API->>API: Generate JWT {sub: id, role: role}
    API-->>Client: 200 OK {access_token}
    
    Note over Client, API: Later...
    
    Client->>API: GET /users/me (Auth: Bearer token)
    API->>API: Decode Token -> Extract ID
    API->>DB: Find User by ID
    DB-->>API: Return User
    API-->>Client: 200 OK {User Profile}
```

---

## 5. Running the Code

1.  **Install**:
    ```bash
    pip install "fastapi[all]" "motor" "passlib[bcrypt]" "python-jose[cryptography]" "phonenumbers"
    ```

2.  **Run**:
    ```bash
    uvicorn app.main:app --reload
    ```

3.  **Test Registration**:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/auth/register" \
         -H "Content-Type: application/json" \
         -d '{"phone": "+1 (415) 555-2671", "password": "securepassword", "full_name": "Role User", "role": "sales_manager"}'
    ```

4.  **Test Login**:
    ```bash
    curl -X POST "http://localhost:8000/api/v1/auth/login" \
         -H "Content-Type: application/json" \
         -d '{"identifier": "+14155552671", "password": "securepassword"}'
    ```

5.  **Test /me**:
    ```bash
    # Copy access_token from login response
    curl -X GET "http://localhost:8000/api/v1/users/me" \
         -H "Authorization: Bearer <access_token>"
    ```

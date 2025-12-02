# Module 03: Security Deep Dive

**"Secure by Design"**

We identified "Security" as a Non-Functional Requirement (NFR) in Module 00. Now we implement it.

## 1. RBAC (Role-Based Access Control)
*   **Problem**: How to prevent a Sales Person from deleting a Lead?
*   **Solution**: Assign roles (Admin, Manager, Sales) and check permissions.

## 2. Before & After: Security Implementation

### ❌ Before: Insecure Direct Object Reference (IDOR)
*Vulnerable Code*

```python
# ❌ BAD: Trusting user input blindly
@app.get("/leads/{lead_id}")
async def get_lead(lead_id: str):
    # Vulnerability: Any user can fetch ANY lead just by guessing the ID!
    return await db.leads.find_one({"_id": lead_id})
```
*   **Impact**: Data Breach. A competitor could scrape all your leads.

### ✅ After: RBAC + Row-Level Security
*Secure Code*

```python
# ✅ GOOD: Checking ownership and role
@app.get("/leads/{lead_id}")
async def get_lead(
    lead_id: str, 
    user: User = Depends(get_current_user) # 1. Auth
):
    # 2. Row-Level Security
    query = {"_id": lead_id}
    if user.role != "admin":
        query["assigned_to"] = user.id  # Force filter by owner
        
    lead = await db.leads.find_one(query)
    if not lead:
        raise HTTPException(404) # Don't leak existence
    return lead
```
*   **Impact**:
    *   **Confidentiality**: Users only see their own data.
    *   **Compliance**: Meets GDPR/SOC2 requirements.

---

## 3. Deep Dive Topics
*   [RBAC Deep Dive](./rbac_deep_dive.md)
*   [OWASP Top 10](./owasp_top10_fastapi.md)
*   [JWT vs Sessions](./jwt_deep_dive.md)

---

## ⏭️ Next Step
Security is tight. Now let's make it fast.
Go to **[Module 04: Data Structures Deep Dive](../04_data_structures_deep_dive/README.md)**.

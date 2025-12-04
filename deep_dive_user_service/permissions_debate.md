# The Great Debate: Hierarchies, Field-Level Permissions & OOP Inheritance

**Your Scenario**: `company_owner -> Admin -> Sales_manager -> Sales_person`
**Your Questions**:
1. Can Zanzibar handle hierarchies and field-level permissions?
2. Should we use OOP inheritance for roles instead?

Let me debate both sides.

---

## Part 1: Zanzibar & Your Hierarchy

### ✅ YES, Zanzibar Can Handle This

**The Schema**:
```yaml
definition user {}

definition organization {
  relation owner: user
  relation admin: user
  relation sales_manager: user
  relation sales_person: user
  
  # Hierarchy: Each role inherits from the next
  permission manage_all = owner
  permission manage_users = owner + admin
  permission manage_leads = owner + admin + sales_manager
  permission view_leads = owner + admin + sales_manager + sales_person
}

definition lead {
  relation organization: organization
  relation assigned_to: user
  
  # Full access
  permission edit = organization->manage_leads
  permission view = organization->view_leads + assigned_to
  
  # Field-level (This is where it gets interesting)
  permission view_contact_info = organization->manage_leads + assigned_to
  permission view_revenue = organization->manage_leads
}
```

**Example Tuples**:
```
(org:acme, owner, user:alice)
(org:acme, sales_manager, user:bob)
(lead:123, organization, org:acme)
(lead:123, assigned_to, user:charlie)
```

**Query Results**:
*   "Can Bob (sales_manager) view lead:123?" → **YES** (via org hierarchy)
*   "Can Charlie (sales_person) view lead:123?" → **YES** (assigned_to)
*   "Can Charlie view revenue of lead:123?" → **NO** (needs manage_leads)

---

## Part 2: Field-Level Permissions (The MongoDB Problem)

### ❌ Zanzibar CANNOT Filter MongoDB Fields Directly

**The Reality**:
Zanzibar answers: "Can user X perform action Y on resource Z?"
It does **NOT** say: "Return only these fields from MongoDB."

**The Solution: Application-Layer Filtering**

```python
# In your FastAPI endpoint
async def get_lead(lead_id: str, current_user: User):
    # 1. Check base permission
    can_view = await zanzibar.check("lead:123", "view", f"user:{current_user.id}")
    if not can_view:
        raise HTTPException(403)
    
    # 2. Fetch full document
    lead = await db.leads.find_one({"_id": lead_id})
    
    # 3. Check field-level permissions
    can_view_revenue = await zanzibar.check("lead:123", "view_revenue", f"user:{current_user.id}")
    
    # 4. Filter fields based on permissions
    if not can_view_revenue:
        lead.pop("revenue", None)
        lead.pop("commission", None)
    
    return lead
```

**The Cost**: You make **multiple Zanzibar calls** per request. At scale, this is expensive.

---

## Part 3: The OOP Inheritance Debate

### Your Proposal: Use Python Class Inheritance

```python
class Role:
    def can_view_lead(self, lead): return False
    def can_edit_lead(self, lead): return False
    def can_view_revenue(self, lead): return False

class SalesPerson(Role):
    def can_view_lead(self, lead):
        return lead.assigned_to == self.user_id

class SalesManager(SalesPerson):
    def can_view_lead(self, lead):
        return True  # Can view all
    
    def can_view_revenue(self, lead):
        return True

class Admin(SalesManager):
    def can_edit_lead(self, lead):
        return True
```

### 🔴 My Verdict: **BAD IDEA** (Here's Why)

#### Con #1: Tight Coupling
*   Your **business logic** (permissions) is now **hardcoded** in Python classes.
*   To change a permission, you need to **deploy new code**.
*   In Zanzibar, you just update a tuple (no deployment).

#### Con #2: No Runtime Flexibility
*   What if you want to give Bob (a sales_person) temporary admin access?
*   With OOP: You'd need to change his `role` field and restart the app.
*   With Zanzibar: Just add a tuple `(org:acme, admin, user:bob)`.

#### Con #3: Multi-Tenancy Nightmare
*   What if Bob is a `sales_manager` in Org A but a `sales_person` in Org B?
*   With OOP: You'd need a `role_per_org` dict. Messy.
*   With Zanzibar: Natural. Tuples are scoped to resources.

#### Con #4: Testing Hell
*   To test permissions, you'd need to instantiate classes, mock users, etc.
*   With Zanzibar: You write declarative tests on tuples.

### ✅ When OOP Inheritance IS Good

**Use Case**: **Strategy Pattern** for business logic.
```python
class LeadProcessor:
    def process(self, lead): pass

class StandardProcessor(LeadProcessor):
    def process(self, lead):
        # Standard flow
        pass

class PremiumProcessor(LeadProcessor):
    def process(self, lead):
        # Premium flow with extra steps
        pass
```
This is **behavior**, not **permissions**. Big difference.

---

## Part 4: The Pragmatic Middle Ground (My Recommendation)

For your CRM, I'd use a **Hybrid Approach**:

### Phase 1 (MVP): Enum + MongoDB Queries
```python
class UserRole(str, Enum):
    COMPANY_OWNER = "company_owner"
    ADMIN = "admin"
    SALES_MANAGER = "sales_manager"
    SALES_PERSON = "sales_person"

# In your endpoint
async def get_leads(current_user: User):
    if current_user.role == UserRole.SALES_PERSON:
        # Row-level security
        query = {"assigned_to": current_user.id}
    else:
        # Managers and above see all
        query = {}
    
    leads = await db.leads.find(query).to_list(100)
    
    # Field-level filtering
    if current_user.role == UserRole.SALES_PERSON:
        for lead in leads:
            lead.pop("revenue", None)
    
    return leads
```

**Pros**:
*   Simple. No external service.
*   Fast (single DB query).

**Cons**:
*   Hardcoded logic.
*   Doesn't scale to complex permissions.

### Phase 2 (Scale): Migrate to Zanzibar
When you hit these problems:
*   "We need to share leads across teams."
*   "We need temporary access grants."
*   "We need audit logs of who accessed what."

Then migrate to Zanzibar/SpiceDB.

---

## Part 5: The Decision Matrix

| Requirement | Enum + Mongo | OOP Inheritance | Zanzibar |
|:---|:---:|:---:|:---:|
| Simple hierarchy (4 roles) | ✅ | ⚠️ | ⚠️ Overkill |
| Field-level permissions | ✅ | ✅ | ✅ (+ App filter) |
| Multi-tenancy | ⚠️ Hacky | ❌ | ✅ |
| Runtime changes | ❌ | ❌ | ✅ |
| Audit logs | ⚠️ Manual | ❌ | ✅ Built-in |
| Complexity | Low | Medium | High |
| Latency | 5ms | 0ms | 10-50ms |

---

## Final Answer

**For Your CRM**:
1.  **Start with Enum + MongoDB** (What we have in Chapter 1).
2.  **Add field filtering** in the application layer.
3.  **DO NOT use OOP inheritance** for permissions. Use it for business logic only.
4.  **Migrate to Zanzibar** when you need:
    *   Cross-team lead sharing.
    *   Temporary access grants.
    *   Complex org hierarchies.

**The Rule**: Permissions are **data**, not **code**. Store them in a database (Mongo or Zanzibar), not in Python classes.

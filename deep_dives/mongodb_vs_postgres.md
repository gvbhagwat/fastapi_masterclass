# Deep Dive: MongoDB vs Postgres

## When MongoDB is WRONG

### Problem 1: Lack of Transactions (Pre 4.0)
MongoDB didn't support multi-document ACID transactions until version 4.0 (2018). Even now, they're slower than Postgres.

**Bad Code (MongoDB - Race Condition)**:
```python
# Two concurrent requests to transfer a lead
async def transfer_lead(lead_id, from_user, to_user):
    # Step 1: Read lead
    lead = await db.leads.find_one({"_id": lead_id, "owner": from_user})
    
    # ⚠️ RACE CONDITION: Another request could modify the lead here!
    
    # Step 2: Update lead
    await db.leads.update_one(
        {"_id": lead_id},
        {"$set": {"owner": to_user}}
    )
    # If two requests run simultaneously, you could lose data!
```

**Good Code (Postgres - ACID)**:
```python
async def transfer_lead(lead_id, from_user, to_user):
    async with db.transaction():  # ✅ ACID Transaction
        lead = await db.execute(
            "SELECT * FROM leads WHERE id = $1 AND owner = $2 FOR UPDATE",
            lead_id, from_user
        )
        if not lead:
            raise ValueError("Lead not found or unauthorized")
        
        await db.execute(
            "UPDATE leads SET owner = $1 WHERE id = $2",
            to_user, lead_id
        )
    # Transaction guarantees atomicity - updates happen together or not at all
```

### Problem 2: No Foreign Keys
MongoDB has no concept of foreign keys or referential integrity.

**Bad Code (MongoDB - Orphaned Data)**:
```python
# Delete a user
await db.users.delete_one({"_id": user_id})

# ⚠️ PROBLEM: Leads still reference this user!
# There's no CASCADE DELETE
orphaned_leads = await db.leads.find({"assigned_to": user_id})
# You have to manually clean up
```

**Good Code (Postgres - Referential Integrity)**:
```sql
CREATE TABLE users (id UUID PRIMARY KEY);
CREATE TABLE leads (
    id UUID PRIMARY KEY,
    assigned_to UUID REFERENCES users(id) ON DELETE CASCADE
);

-- When you delete a user, Postgres automatically handles leads
DELETE FROM users WHERE id = '123';
-- All leads with assigned_to = '123' are also deleted (or set to NULL if you use ON DELETE SET NULL)
```

### Problem 3: Join Performance
MongoDB's `$lookup` (join) is SLOW compared to Postgres.

**Bad Code (MongoDB - Slow Join)**:
```python
# Get all leads with user details
pipeline = [
    {
        "$lookup": {
            "from": "users",
            "localField": "assigned_to",
            "foreignField": "_id",
            "as": "user_info"
        }
    }
]
results = await db.leads.aggregate(pipeline).to_list(length=100)
# ⚠️ This does a full collection scan on users for EACH lead
```

**Good Code (Postgres - Indexed Join)**:
```sql
-- Postgres optimizes this with indexes
SELECT l.*, u.name, u.email
FROM leads l
LEFT JOIN users u ON l.assigned_to = u.id;
-- Uses index on users.id, executes in milliseconds
```

## When MongoDB is RIGHT

### Use Case 1: Flexible Schema
CRM with "Custom Fields" that change per client.

**Good Code (MongoDB - Flexible Schema)**:
```python
# Client A wants "Industry" and "Budget"
lead_a = {
    "_id": "...",
    "name": "Acme Corp",
    "custom_fields": {
        "industry": "SaaS",
        "budget": 100000
    }
}

# Client B wants "Shoe Size" and "Favorite Color"
lead_b = {
    "_id": "...",
    "name": "Fashionista",
    "custom_fields": {
        "shoe_size": 10,
        "favorite_color": "red"
    }
}
# No migrations needed!
```

**Bad Code (Postgres - Rigid Schema)**:
```sql
-- You'd need JSONB or EAV (Entity-Attribute-Value) anti-pattern
CREATE TABLE leads (
    id UUID,
    name TEXT,
    custom_fields JSONB  -- Less efficient than Mongo
);

-- Or worse, a terrible EAV table:
CREATE TABLE lead_attributes (
    lead_id UUID,
    key TEXT,
    value TEXT
);
-- This is SLOW and hard to query
```

## The Verdict

| Use Case | Winner | Why |
|:---------|:-------|:----|
| Financial Transactions | **Postgres** | ACID guarantees |
| User Management (with billing) | **Postgres** | Foreign keys, relationships |
| CRM with Custom Fields | **MongoDB** | Schema flexibility |
| Analytics (OLAP) | **Postgres** | Better aggregations |
| Logging / Time-Series | **MongoDB** | Write-heavy, flexible schema |

## Citations
1. **MongoDB Transactions**: [MongoDB 4.0 Release](https://www.mongodb.com/blog/post/mongodb-40-now-ga) - "Multi-document ACID transactions".
2. **Postgres vs Mongo Joins**: [Use The Index, Luke](https://use-the-index-luke.com/sql/join) - "Join performance".
3. **Schema Design**: [MongoDB Schema Design Patterns](https://www.mongodb.com/blog/post/building-with-patterns-a-summary) - When to use Mongo.

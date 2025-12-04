#!/usr/bin/env python3
"""
MongoDB setup script for User Service.

This script:
1. Creates the database
2. Creates collections
3. Creates indexes
4. Inserts dummy data for testing

Run: python scripts/setup_db.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime

# Configuration
MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "user_service_dev"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def setup_database():
    """Setup MongoDB database with collections and dummy data."""
    print(f"Connecting to MongoDB at {MONGO_URL}...")
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # ========================================================================
    # 1. CREATE INDEXES
    # ========================================================================
    print("\n📊 Creating indexes...")
    
    # Phone index (unique, primary identifier)
    await db.users.create_index("phone", unique=True)
    print("✓ Created unique index on 'phone'")
    
    # Email index (unique, sparse - allows multiple NULLs)
    await db.users.create_index("email", unique=True, sparse=True)
    print("✓ Created sparse unique index on 'email'")
    
    # Role + Active compound index (for admin queries)
    await db.users.create_index([("role", 1), ("is_active", 1)])
    print("✓ Created compound index on 'role' + 'is_active'")
    
    # ========================================================================
    # 2. INSERT DUMMY DATA
    # ========================================================================
    print("\n👥 Inserting dummy users...")
    
    # Clear existing data
    await db.users.delete_many({})
    
    dummy_users = [
        {
            "phone": "+14155551001",
            "email": "owner@company.com",
            "hashed_password": pwd_context.hash("password123"),
            "full_name": "Alice Owner",
            "role": "company_owner",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None
        },
        {
            "phone": "+14155551002",
            "email": "admin@company.com",
            "hashed_password": pwd_context.hash("password123"),
            "full_name": "Bob Admin",
            "role": "admin",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None
        },
        {
            "phone": "+14155551003",
            "email": "manager@company.com",
            "hashed_password": pwd_context.hash("password123"),
            "full_name": "Charlie Manager",
            "role": "sales_manager",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None
        },
        {
            "phone": "+14155551004",
            "email": "sales@company.com",
            "hashed_password": pwd_context.hash("password123"),
            "full_name": "Diana Sales",
            "role": "sales_person",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None
        },
        {
            "phone": "+14155551005",
            "email": None,  # User without email
            "hashed_password": pwd_context.hash("password123"),
            "full_name": "Eve NoEmail",
            "role": "sales_person",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None
        }
    ]
    
    result = await db.users.insert_many(dummy_users)
    print(f"✓ Inserted {len(result.inserted_ids)} users")
    
    # ========================================================================
    # 3. VERIFY SETUP
    # ========================================================================
    print("\n🔍 Verifying setup...")
    
    # Count users
    count = await db.users.count_documents({})
    print(f"✓ Total users: {count}")
    
    # List indexes
    indexes = await db.users.index_information()
    print(f"✓ Indexes created: {len(indexes)}")
    for idx_name, idx_info in indexes.items():
        print(f"  - {idx_name}: {idx_info['key']}")
    
    # ========================================================================
    # 4. PRINT TEST CREDENTIALS
    # ========================================================================
    print("\n🔑 Test Credentials (all passwords: 'password123'):")
    print("-" * 60)
    for user in dummy_users:
        print(f"Phone: {user['phone']:20} Role: {user['role']:20} Email: {user['email'] or 'N/A'}")
    print("-" * 60)
    
    print("\n✅ Database setup complete!")
    print(f"\nDatabase: {DB_NAME}")
    print(f"Collection: users")
    print(f"\nYou can now start the service with: uvicorn app.main:app --reload")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(setup_database())

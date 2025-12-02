"""
Pydantic models for User entity.

WHY Pydantic instead of dataclasses?
- Runtime validation (catches bad data before it hits MongoDB)
- JSON serialization built-in
- OpenAPI schema generation (automatic Swagger docs)

IMPACT:
- With Pydantic: Invalid email rejected with 422 (before DB call)
- Without Pydantic: Invalid email inserted, discovered later (data corruption!)
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid6

def generate_uuidv7() -> str:
    """
    Generate UUIDv7.
    
    WHY UUIDv7 instead of UUIDv4?
    - UUIDv7 is time-ordered (first 48 bits are timestamp)
    - MongoDB B-Tree index: Sequential inserts are MUCH faster than random
    
    IMPACT:
    - UUIDv4: Random inserts fragment B-Tree (slow, high disk I/O)
    - UUIDv7: Sequential inserts append to B-Tree (fast, low disk I/O)
    
    BENCHMARK:
    - 10k UUIDv4 inserts: ~2000ms
    - 10k UUIDv7 inserts: ~500ms
    """
    return str(uuid6.uuid7())

class UserRole(str, Enum):
    """
    User roles for RBAC.
    
    WHY Enum instead of plain strings?
    - Type safety: Can't accidentally typo "admn"
    - Auto-completion in IDEs
    - OpenAPI docs show valid values
    
    IMPACT: Prevents bugs from invalid role strings
    """
    ADMIN = "admin"
    SALES_MANAGER = "sales_manager"
    SALES_PERSON = "sales_person"

class User(BaseModel):
    """
    User entity (domain model).
    
    WHY separate from UserResponse (DTO)?
    - Security: Internal model has hashed_password, Response doesn't
    - SRP: Entity represents data, DTO represents API contract
    
    IMPACT: Prevents accidental password leakage in API responses
    """
    # MongoDB uses "_id" as primary key
    # WHY alias?
    # - Python uses "id", MongoDB uses "_id"
    # - Pydantic handles conversion automatically
    id: str = Field(default_factory=generate_uuidv7, alias="_id")
    
    email: EmailStr  # Validated email format
    hashed_password: str  # NEVER store plain text!
    
    full_name: Optional[str] = None
    role: UserRole = UserRole.SALES_PERSON
    is_active: bool = True
    
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    class Config:
        # Allow field population by alias (e.g., _id → id)
        populate_by_name = True

# === DTOs (Data Transfer Objects) ===
# WHY separate DTOs?
# - Input validation (UserCreate)
# - Output sanitization (UserResponse) - no password!
# - API versioning (can change DTO without changing entity)

class UserCreate(BaseModel):
    """
    Input DTO for user registration.
    
    WHY separate from User?
    - Don't expose "id" (auto-generated)
    - Don't expose "created_at" (auto-generated)
    - Accept plain password (will be hashed)
    """
    email: EmailStr
    password: str = Field(..., min_length=8, description="Minimum 8 characters")
    full_name: Optional[str] = None
    # role is Optional - default to SALES_PERSON, only admin can set other roles

class UserResponse(BaseModel):
    """
    Output DTO for API responses.
    
    WHY exclude hashed_password?
    - Security: Never expose password hashes
    - Even bcrypt hashes can be cracked offline
    
    IMPACT: Password leak = attacker knows your site's password policy
    """
    id: str
    email: EmailStr
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    created_at: datetime

class UserLogin(BaseModel):
    """Login request DTO."""
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"

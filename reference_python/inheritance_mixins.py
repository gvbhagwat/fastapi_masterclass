# inheritance_mixins.py
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

# --- 1. The Mixin ---
class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None

# --- 2. The Base DB Model ---
class DBModel(BaseModel):
    id: str
    is_active: bool = True

# --- 3. The Concrete Model ---
# Inherits from both!
class User(DBModel, TimestampMixin):
    username: str
    email: str

class Product(DBModel, TimestampMixin):
    name: str
    price: float

if __name__ == "__main__":
    user = User(id="u123", username="johndoe", email="john@example.com")
    print(f"User: {user.model_dump_json(indent=2)}")
    # Output will have id, is_active, created_at, username, email
    
    # Notice we didn't have to define created_at or id on User explicitly.
    # This is how you keep your models DRY (Don't Repeat Yourself).

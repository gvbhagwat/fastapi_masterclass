from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
import phonenumbers
from phonenumbers import NumberParseException

# --- Domain Models (Pydantic) ---

from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    SALES_MANAGER = "sales_manager"
    SALES_PERSON = "sales_person"

class UserRegister(BaseModel):
    phone: str = Field(..., description="International format e.g. +14155552671")
    password: str = Field(..., min_length=8)
    full_name: str
    email: Optional[EmailStr] = None
    role: UserRole = UserRole.SALES_PERSON # Default role

    @validator("phone")
    def validate_phone(cls, v):
        try:
            parsed_number = phonenumbers.parse(v, None)
            if not phonenumbers.is_valid_number(parsed_number):
                raise ValueError("Invalid phone number")
            return phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
        except NumberParseException:
            raise ValueError("Invalid phone number format. Use E.164 (e.g. +14155552671)")

class UserLogin(BaseModel):
    identifier: str # Phone OR Email
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None

from datetime import datetime

class UserResponse(BaseModel):
    id: str
    phone: str
    email: Optional[EmailStr] = None
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None

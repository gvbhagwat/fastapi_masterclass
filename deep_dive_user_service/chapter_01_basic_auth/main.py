from fastapi import FastAPI, HTTPException, Depends, Body
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
import os
import uvicorn
import phonenumbers
from phonenumbers import NumberParseException

# --- Configuration ---
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = "chapter_01_db"

# --- Security ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# --- Database ---
client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]
users_collection = db.users

# Ensure indexes (Run this on startup)
async def create_indexes():
    # Phone is PRIMARY now (Required + Unique)
    await users_collection.create_index("phone", unique=True)
    
    # Email is SECONDARY (Optional + Unique + Sparse)
    # Sparse is needed because many users might have email: null
    await users_collection.create_index("email", unique=True, sparse=True)

# --- Models ---
class UserRegister(BaseModel):
    phone: str = Field(..., description="International format e.g. +14155552671")
    password: str = Field(..., min_length=8)
    full_name: str
    email: Optional[EmailStr] = None

    @validator("phone")
    def validate_phone(cls, v):
        try:
            # 1. Parse the number
            # None implies we expect international format (starting with +)
            parsed_number = phonenumbers.parse(v, None)
            
            # 2. Check validity (length, region, etc.)
            if not phonenumbers.is_valid_number(parsed_number):
                raise ValueError("Invalid phone number")
            
            # 3. Format to E.164 (Standard for DB storage)
            # Example: +1 (415) 555-2671 -> +14155552671
            return phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
        except NumberParseException:
            raise ValueError("Invalid phone number format. Use E.164 (e.g. +14155552671)")

class UserLogin(BaseModel):
    identifier: str # Can be phone OR email
    password: str

class EmailUpdate(BaseModel):
    email: EmailStr

class UserResponse(BaseModel):
    id: str
    phone: str
    full_name: str
    email: Optional[EmailStr] = None

# --- App ---
app = FastAPI(title="Chapter 1: Phone-First Auth")

@app.on_event("startup")
async def startup_db_client():
    await create_indexes()

@app.post("/api/v1/register", response_model=UserResponse)
async def register(user: UserRegister):
    # 1. Check if phone exists (Primary check)
    if await users_collection.find_one({"phone": user.phone}):
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # 2. Check if email exists (if provided)
    if user.email and await users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 3. Create user document
    user_doc = {
        "phone": user.phone, # E.164 format
        "email": user.email, # Optional
        "hashed_password": hash_password(user.password),
        "full_name": user.full_name,
        "is_active": True
    }
    
    # 4. Insert
    result = await users_collection.insert_one(user_doc)
    
    return {
        "id": str(result.inserted_id),
        "phone": user.phone,
        "email": user.email,
        "full_name": user.full_name
    }

@app.post("/api/v1/login")
async def login(creds: UserLogin):
    # 1. Normalize identifier if it looks like a phone number
    identifier = creds.identifier
    try:
        # Try to parse as phone to normalize to E.164 for lookup
        parsed = phonenumbers.parse(identifier, None)
        if phonenumbers.is_valid_number(parsed):
            identifier = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except NumberParseException:
        pass # It might be an email, leave it as is

    # 2. Find user by Phone OR Email
    user = await users_collection.find_one({
        "$or": [
            {"phone": identifier},
            {"email": identifier}
        ]
    })
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    # 3. Verify Password
    if not verify_password(creds.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
        
    return {"message": "Login successful", "user_id": str(user["_id"])}

@app.put("/api/v1/users/{phone}/email", response_model=UserResponse)
async def update_email(phone: str, update: EmailUpdate):
    # 1. Normalize phone for lookup
    try:
        parsed = phonenumbers.parse(phone, None)
        formatted_phone = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except NumberParseException:
        raise HTTPException(status_code=400, detail="Invalid phone format")

    # 2. Check if email is taken
    if await users_collection.find_one({"email": update.email}):
        raise HTTPException(status_code=400, detail="Email already in use")
        
    # 3. Update user
    result = await users_collection.find_one_and_update(
        {"phone": formatted_phone},
        {"$set": {"email": update.email}},
        return_document=True
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
        
    return {
        "id": str(result["_id"]),
        "phone": result["phone"],
        "email": result["email"],
        "full_name": result["full_name"]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

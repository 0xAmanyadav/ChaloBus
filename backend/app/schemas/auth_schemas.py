from pydantic import BaseModel, EmailStr
from typing import Optional

# 1. Jab user signup karega toh kya data bhejna hoga
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone_number: Optional[str] = None
    role: str = "PASSENGER"  # By default user passenger hoga

# 2. Jab user login karega toh kya data bhejna hoga
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 3. Jab successfully login ho jayega toh response me token return hoga
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class DriverLogin(BaseModel):
    phone: str
    password: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str
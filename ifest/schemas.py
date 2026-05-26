from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# ─── AUTH ───
class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    college: Optional[str] = None
    phone: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    college: Optional[str] = None
    phone: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AuthResponse(BaseModel):
    access_token: str
    user: UserOut

# ─── EVENTS ───
class EventRegisterRequest(BaseModel):
    event_name: str
    event_category: Optional[str] = None

class EventRegistrationOut(BaseModel):
    id: int
    event_name: str
    event_category: Optional[str] = None
    registered_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# ─── CONTACT ───
class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    message: str

# ─── CHAT ───
class ChatHistoryItem(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    history: Optional[List[ChatHistoryItem]] = []

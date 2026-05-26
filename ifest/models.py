from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    id             = Column(Integer, primary_key=True, index=True)
    name           = Column(String(120), nullable=False)
    email          = Column(String(200), unique=True, index=True, nullable=False)
    college        = Column(String(200), nullable=True)
    phone          = Column(String(20), nullable=True)
    hashed_password = Column(String(256), nullable=False)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())

class EventRegistration(Base):
    __tablename__ = "event_registrations"
    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_name     = Column(String(120), nullable=False)
    event_category = Column(String(60), nullable=True)
    registered_at  = Column(DateTime(timezone=True), server_default=func.now())

class ContactMessage(Base):
    __tablename__ = "contact_messages"
    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(120), nullable=False)
    email      = Column(String(200), nullable=False)
    message    = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ChatLog(Base):
    __tablename__ = "chat_logs"
    id         = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), nullable=True)
    message    = Column(Text, nullable=False)
    reply      = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

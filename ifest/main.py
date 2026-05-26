from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import httpx, os, json

from database import get_db, engine
import models, schemas
from auth import hash_password, verify_password, create_token, decode_token

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="i'FEST'26 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

# ─── HELPERS ───────────────────────────────────────────────────
def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = decode_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(models.User).filter(models.User.id == payload["sub"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload:
        return None
    return db.query(models.User).filter(models.User.id == payload["sub"]).first()

# ─── HEALTH ────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "online", "event": "i'FEST'26", "theme": "The Unknown Intelligence"}

# ─── AUTH ──────────────────────────────────────────────────────
@app.post("/api/auth/register", response_model=schemas.AuthResponse)
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        name=payload.name,
        email=payload.email,
        college=payload.college,
        phone=payload.phone,
        hashed_password=hash_password(payload.password)
    )
    db.add(user); db.commit(); db.refresh(user)
    token = create_token({"sub": user.id})
    return {"access_token": token, "user": user}

@app.post("/api/auth/login", response_model=schemas.AuthResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token({"sub": user.id})
    return {"access_token": token, "user": user}

@app.get("/api/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user

# ─── EVENTS ────────────────────────────────────────────────────
@app.post("/api/events/register")
def register_event(
    payload: schemas.EventRegisterRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(models.EventRegistration).filter(
        models.EventRegistration.user_id == current_user.id,
        models.EventRegistration.event_name == payload.event_name
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already registered for this event")
    reg = models.EventRegistration(
        user_id=current_user.id,
        event_name=payload.event_name,
        event_category=payload.event_category
    )
    db.add(reg); db.commit(); db.refresh(reg)
    return {"message": f"Registered for {payload.event_name}", "registration": reg}

@app.get("/api/events/my")
def my_events(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    regs = db.query(models.EventRegistration).filter(
        models.EventRegistration.user_id == current_user.id
    ).all()
    return regs

@app.get("/api/events/all")
def all_events(db: Session = Depends(get_db)):
    return db.query(models.EventRegistration).all()

# ─── CONTACT ───────────────────────────────────────────────────
@app.post("/api/contact")
def contact(payload: schemas.ContactRequest, db: Session = Depends(get_db)):
    msg = models.ContactMessage(
        name=payload.name,
        email=payload.email,
        message=payload.message
    )
    db.add(msg); db.commit()
    return {"message": "Transmission received!"}

# ─── CHATBOT ───────────────────────────────────────────────────
SYSTEM_PROMPT = """You are ARIA (Autonomous Response Intelligence Assistant), the official AI guide for i'FEST'26 — the premier technology and innovation festival by CHARUSAT University themed "The Unknown Intelligence".

Festival Details:
- Date: October 9-11, 2026
- Theme: The Unknown Intelligence
- Prize Pool: ₹5 Lakhs
- Events: 50+ events, 2000+ participants
- Duration: 3 Days

Events:
- RoboWars (Robo): Autonomous battle machines
- AI Odyssey (Tech): Train models, crack datasets
- Code Wars (Tech): 48-hour coding marathon
- Cipher Break (Fun): Cryptography & decryption
- Drone Maze (Robo): Autonomous drone navigation
- Game Jam (Fun): 24-hour game development
- Web Blitz (Tech): 6-hour web app development
- Tech Quiz (Fun): CS, AI, astronomy knowledge

Registration: Free — create an account on the website and register for events.
Contact: Use the contact form or WhatsApp link on the website.
WhatsApp: For quick queries, click the WhatsApp button.

Be enthusiastic, helpful, and keep responses concise (2-4 sentences max unless asked for details). Use sci-fi/tech language to match the festival theme. Always encourage participation."""

@app.post("/api/chat")
async def chat(payload: schemas.ChatRequest, db: Session = Depends(get_db)):
    # Build messages from history + new message
    messages = []
    for h in (payload.history or []):
        if h.role in ("user", "assistant"):
            messages.append({"role": h.role, "content": h.content})
    # Ensure last message is the current one (deduplicate if already in history)
    if not messages or messages[-1]["content"] != payload.message or messages[-1]["role"] != "user":
        messages.append({"role": "user", "content": payload.message})

    # Save to DB
    chat_log = models.ChatLog(
        session_id=payload.session_id or "anon",
        message=payload.message
    )
    db.add(chat_log); db.commit()

    try:
        api_key = os.getenv("XAI_API_KEY", "")
        if not api_key:
            return {"reply": "⚡ ARIA is initializing... Set ANTHROPIC_API_KEY in your .env to power the chatbot."}

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 400,
                    "system": SYSTEM_PROMPT,
                    "messages": messages
                }
            )
            resp.raise_for_status()
            data = resp.json()
            reply = data["content"][0]["text"]

        # Update DB log with reply
        chat_log.reply = reply
        db.commit()
        return {"reply": reply, "session_id": payload.session_id}

    except httpx.HTTPStatusError as e:
        return {"reply": f"⚡ Signal disrupted. API error {e.response.status_code}. Check your API key."}
    except Exception as e:
        return {"reply": "⚡ ARIA offline. Please check the server logs."}

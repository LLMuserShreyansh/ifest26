# i'FEST'26 Backend API

FastAPI backend for the i'FEST'26 — The Unknown Intelligence festival website.

## Features
- **Auth** — Register / Login with JWT tokens (72hr expiry)
- **Event Registration** — Users register for events; state synced to the frontend
- **Contact Form** — Messages stored in DB
- **ARIA Chatbot** — Powered by Claude (Anthropic), knows all festival details
- **SQLite** by default (zero setup), swap to PostgreSQL for production

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
```
Edit `.env` and set:
- `ANTHROPIC_API_KEY` — from https://console.anthropic.com (for the chatbot)
- `SECRET_KEY` — any long random string for JWT signing

### 3. Run the server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API is now live at **http://localhost:8000**
Interactive docs: **http://localhost:8000/docs**

---

## Connecting the Frontend

The HTML file already points to `http://localhost:8000` via:
```js
const API = 'http://localhost:8000';
```
No changes needed for local development.

For production, update `API` in the HTML to your deployed server URL.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | No | Server status check |
| POST | `/api/auth/register` | No | Create account |
| POST | `/api/auth/login` | No | Login, get JWT |
| GET | `/api/auth/me` | Yes | Get current user |
| POST | `/api/events/register` | Yes | Register for an event |
| GET | `/api/events/my` | Yes | My event registrations |
| POST | `/api/contact` | No | Submit contact message |
| POST | `/api/chat` | No | Chat with ARIA bot |

---

## Chatbot (ARIA)

The chatbot uses **Claude Haiku** via the Anthropic API.  
Set `ANTHROPIC_API_KEY` in `.env` — the chatbot shows a placeholder message if the key is missing.

ARIA is pre-configured with full knowledge of i'FEST'26: dates, events, prize pool, registration flow, etc.

---

## Database

- **Default**: SQLite (`ifest26.db` created automatically on first run)
- **Production**: Set `DATABASE_URL=postgresql://user:pass@host/dbname` in `.env`

Tables created automatically:
- `users`
- `event_registrations`
- `contact_messages`
- `chat_logs`

---

## Production Deployment

```bash
# Install production server
pip install gunicorn

# Run with multiple workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

Remember to:
1. Set a strong `SECRET_KEY`
2. Use PostgreSQL instead of SQLite
3. Update CORS `allow_origins` in `main.py` to your frontend domain
4. Use HTTPS in production

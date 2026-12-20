
# Clinic Lead & Booking Intelligence API

A modular FastAPI backend for clinic patient inquiry triage, JWT-protected admin access, and booking readiness checks, powered by LangChain and OpenRouter with a deterministic fallback.

## Features
- **JWT Authentication** (`POST /api/v1/auth/login`) using environment-configured secrets.
- **AI Inquiry Triage** (`POST /api/v1/inquiries/analyze`) via LangChain `ChatOpenAI` (OpenRouter) with safe fallback handling.
- **Admin Patient Management** (`GET /api/v1/admin/patients`) with optional `urgency` query filtering.
- **Health Check** (`GET /health`) for uptime verification.

## Project Structure
```text
clinic-intelligence-api/
├── app/
│   ├── api/
│   ├── core/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
├── .env.example
└── requirements.txt
```

## Setup & Run
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Environment Variables
Create a `.env` file (do not commit real secrets):
```env
SECRET_KEY=your-secret-key
OPENROUTER_API_KEY=your-openrouter-key
```

## Quick API Test (PowerShell)
```powershell
$login = Invoke-RestMethod -Method Post -Uri "[http://127.0.0.1:8000/api/v1/auth/login](http://127.0.0.1:8000/api/v1/auth/login)" -ContentType "application/json" -Body '{"username":"admin","password":"clinic123"}'
$headers = @{ Authorization = "Bearer $($login.access_token)" }

Invoke-RestMethod -Method Get -Uri "[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)"
Invoke-RestMethod -Method Get -Uri "[http://127.0.0.1:8000/api/v1/admin/patients](http://127.0.0.1:8000/api/v1/admin/patients)" -Headers $headers
```


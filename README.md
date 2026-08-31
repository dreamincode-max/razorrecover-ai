# RazorRecover AI

> **Autonomous AI-Driven Failed Payment Recovery & Dunning Engine for Razorpay Merchants**

RazorRecover AI is an autonomous, agentic payment recovery platform that identifies failed transactions, diagnoses root causes with LLMs, predicts optimal recovery probability with ML, applies deterministic financial guardrails, and executes automated recovery interventions (payment links, retries, smart reminders) in **Razorpay Test Mode**.

---

## Architecture Overview

```text
┌──────────────────────────────────────────────────────────────────┐
│                   Frontend (Next.js 16 + React 19)               │
│               Hosted on Vercel | Dark Glassmorphism UI           │
│   Dashboard • Control Center • Cases • Analytics • Audit Trail   │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ HTTPS (REST API / JWT)
                                  ▼
┌──────────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI + Python 3.11)               │
│                 Hosted on Render / Railway                       │
│  ┌─────────────────┐  ┌──────────────────┐  ┌─────────────────┐  │
│  │ Diagnostician   │  │ Strategy Agent   │  │ Financial Policy│  │
│  │ (LLM / Mock)    │  │ (ML Predictor)   │  │ Guardrails (7)  │  │
│  └─────────────────┘  └──────────────────┘  └─────────────────┘  │
└──────────────────┬───────────────────────────────┬───────────────┘
                   │                               │
                   ▼                               ▼
  ┌─────────────────────────────────┐   ┌──────────────────────────┐
  │     Supabase / PostgreSQL       │   │  Razorpay Test Mode API  │
  │  (Migrations & Audit Ledger)    │   │  (rzp_test_* keys only)  │
  └─────────────────────────────────┘   └──────────────────────────┘
```

---

## Repository Structure

```text
ai-razor-pay/
├── frontend/                 # Next.js 16 (App Router + Tailwind CSS + Recharts)
│   ├── src/
│   │   ├── app/              # Routes: dashboard, cases, control-center, analytics, audit, etc.
│   │   ├── components/       # Header, Sidebar, SimulationModal
│   │   └── lib/api.ts        # Typed API client with JWT support
│   ├── vercel.json           # Vercel deployment configuration
│   ├── .env.example          # Frontend environment variables template
│   └── package.json
│
├── backend/                  # FastAPI microservice
│   ├── app/
│   │   ├── main.py           # Application entrypoint & CORS middleware
│   │   ├── config.py         # Pydantic Settings with test-key validation
│   │   ├── db.py             # Supabase client with graceful fallback
│   │   ├── routers/          # API endpoints (dashboard, cases, agent, audit, etc.)
│   │   └── services/         # Agents, policies, ML models, auth service
│   ├── Procfile              # Render / Railway / Heroku process manager
│   ├── render.yaml           # Render Infrastructure-as-Code Blueprint
│   ├── railway.json          # Railway deployment configuration
│   ├── requirements.txt      # Python dependencies
│   └── .env.example          # Backend environment variables template
│
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql # Database schema with RLS policies
│
├── .env.example              # Unified root environment variables template
└── README.md                 # Deployment & setup documentation
```

---

## Quick Start (Local Development)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv

# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
- Health Check: `http://localhost:8000/health`
- Interactive API Docs: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```
- Open `http://localhost:3000` in your browser.

---

## Production Deployment Guide

### A. Database Setup (Supabase)

1. Create a new project at [supabase.com](https://supabase.com).
2. Go to the **SQL Editor** in your Supabase dashboard.
3. Open `supabase/migrations/001_initial_schema.sql` from this repository and run the script.
4. From **Project Settings -> API**, copy:
   - **Project URL** (`SUPABASE_URL`)
   - **anon public key** (`SUPABASE_ANON_KEY`)
   - **service_role secret key** (`SUPABASE_SERVICE_ROLE_KEY`)
5. From **Project Settings -> Database**, copy the **URI Connection String** (`DATABASE_URL`).

---

### B. Backend Deployment (Render or Railway)

#### Option 1: Deploy on Render

1. Create a new **Web Service** on [render.com](https://render.com) connected to your Git repository.
2. Set the **Root Directory** to `backend`.
3. Set the **Runtime** to `Python 3`.
4. Configure commands:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add the following **Environment Variables**:

| Variable | Recommended Value | Description |
|---|---|---|
| `ENVIRONMENT` | `production` | Enables production security mode |
| `PROJECT_NAME` | `RazorRecover AI` | App name |
| `FRONTEND_URL` | `https://your-app.vercel.app` | Vercel URL for CORS |
| `JWT_SECRET_KEY` | *(Generate via `openssl rand -hex 32`)* | JWT signing secret |
| `AI_PROVIDER` | `mock` or `cloudflare` or `openai` | AI inference backend |
| `PAYMENT_PROVIDER` | `mock` or `razorpay_test` | Payment provider mode |
| `RAZORPAY_KEY_ID` | `rzp_test_...` | Razorpay Test Key ID only |
| `RAZORPAY_KEY_SECRET` | `...` | Razorpay Test Key Secret |
| `SUPABASE_URL` | `https://your-id.supabase.co` | Supabase Project URL |
| `SUPABASE_ANON_KEY` | `...` | Supabase anon key |
| `SUPABASE_SERVICE_ROLE_KEY` | `...` | Supabase service role key |

> Alternatively, connect using the provided `backend/render.yaml` Blueprint.

#### Option 2: Deploy on Railway

1. Create a new Project on [railway.app](https://railway.app) from your Git repository.
2. Set the **Root Directory** to `/backend`.
3. Railway will automatically detect `railway.json` and `Procfile`.
4. Set the same Environment Variables listed above in the Railway dashboard.

---

### C. Frontend Deployment (Vercel)

1. Import your Git repository into [vercel.com](https://vercel.com).
2. Set **Root Directory** to `frontend`.
3. Framework Preset: **Next.js**.
4. In **Environment Variables**, add:

| Variable | Value | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `https://your-backend.onrender.com` | Your deployed backend URL |

5. Click **Deploy**. Vercel will build and assign your production domain.
6. **Crucial Step:** Copy your assigned Vercel URL (e.g. `https://razorrecover.vercel.app`) and update the `FRONTEND_URL` variable in your Render/Railway backend settings so CORS allows requests.

---

## Verification & Health Check

### 1. Backend Health Endpoint
Send a `GET` request to `/health`:
```bash
curl https://your-backend.onrender.com/health
```
Expected Response:
```json
{
  "status": "ok",
  "service": "razorrecover-backend",
  "version": "1.0.0",
  "environment": "production",
  "database_connected": true,
  "payment_provider": "mock",
  "ai_provider": "mock"
}
```

### 2. Frontend Connection
Open your Vercel deployment URL. The top-right header will display:
- **API: Connected** (Green badge) when communication with the backend is established.
- Dynamic data will load into the Dashboard, Cases, Analytics, and Audit Trail pages.

---

## Security & Safety Guardrails

- **Test Mode Only:** This application is configured to strictly reject live Razorpay keys (`rzp_live_*`). Only test mode credentials (`rzp_test_*`) or mock providers are permitted.
- **Zero Secrets Committed:** All secrets, keys, and tokens are read exclusively through environment variables. `.env` and sensitive credential files are excluded in `.gitignore`.
- **CORS Protection:** The backend restricts API requests to explicit allowed origins defined by `FRONTEND_URL` and `ADDITIONAL_CORS_ORIGINS`.
- **Traceback Suppression:** Global exception handling suppresses internal stack traces in production HTTP responses to prevent information leakage.
- **Financial Policy Engine:** All autonomous agent interventions are bounded by 7 deterministic financial safety rules (retry caps, contact frequency limits, opt-out enforcement, high-ticket human escalation).

---

## License

MIT License — Built for Razorpay merchants and fintech innovators.

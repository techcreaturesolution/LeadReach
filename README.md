# LeadReach AI

Full-stack business discovery and lead management platform with AI-powered data enrichment and email campaigns.

## Architecture

```
frontend/          Next.js 16 + React 19 + TypeScript + Tailwind CSS
backend/           Python + FastAPI + SQLAlchemy + Celery
  app/
    agents/        LangGraph AI pipeline (discovery, enrichment, email generation)
    api/routes/    REST API endpoints (auth, search, companies, leads, campaigns, analytics, export)
    models/        SQLAlchemy ORM models (PostgreSQL)
    schemas/       Pydantic request/response schemas
    services/      Business logic layer
    tasks/         Celery async tasks (discovery, campaigns)
    config/        Settings, database connection
    utils/         JWT auth, dependencies, validators
  alembic/         Database migrations
```

## Tech Stack

| Layer       | Technology                                |
|-------------|-------------------------------------------|
| Frontend    | Next.js 16, React 19, TypeScript, Tailwind CSS |
| Backend     | Python 3.12, FastAPI, SQLAlchemy 2.0      |
| Database    | PostgreSQL (Supabase)                     |
| AI/LLM     | LangGraph, OpenRouter (Gemini/GPT)        |
| Queue       | Celery + Redis                            |
| Auth        | JWT + Google OAuth 2.0                    |

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 22+
- PostgreSQL 16+
- Redis 7+

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database URL, API keys, etc.

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local

npm run dev
```

### Docker (full stack)

```bash
cp backend/.env.example backend/.env
# Edit backend/.env

docker compose up --build
```

Services: backend at `:8000`, frontend at `:3000`, PostgreSQL at `:5432`, Redis at `:6379`.

## Core Features

1. **Business Discovery** - Search businesses by city + category via Google Business API and public directories
2. **Data Enrichment** - Multi-agent AI pipeline (website analyzer, contact extractor, social extractor, validator, cleaner)
3. **Lead Database** - Company-centric records with pipeline stages, filtering, and search
4. **Excel Export** - XLSX/CSV export with frozen headers and formatted columns
5. **Email Campaigns** - Multi-step sequences with Gmail/Outlook OAuth and SMTP support
6. **AI Email Generation** - LLM-powered personalized emails (cold, follow-up, re-engagement, referral)
7. **Analytics** - Discovery funnel and outreach performance metrics

## API Endpoints

| Method | Path                          | Description                |
|--------|-------------------------------|----------------------------|
| POST   | `/auth/register`              | Register new user          |
| POST   | `/auth/login`                 | Login with email/password  |
| POST   | `/auth/google`                | Google OAuth login         |
| GET    | `/categories`                 | List search categories     |
| POST   | `/search`                     | Start business discovery   |
| GET    | `/search/{id}/status`         | Poll search progress       |
| GET    | `/companies`                  | List discovered companies  |
| GET    | `/companies/{id}`             | Company detail + contacts  |
| GET    | `/leads`                      | List leads with filters    |
| POST   | `/leads`                      | Add companies as leads     |
| PATCH  | `/leads/{id}`                 | Update lead pipeline stage |
| POST   | `/export`                     | Export to XLSX/CSV         |
| POST   | `/campaigns`                  | Create email campaign      |
| POST   | `/campaigns/{id}/send`        | Launch campaign            |
| GET    | `/analytics/summary`          | Analytics dashboard data   |
| POST   | `/email-accounts/smtp`        | Add SMTP email account     |

## Environment Variables

See `backend/.env.example` and `frontend/.env.example` for all required configuration.

## License

Proprietary - All rights reserved.

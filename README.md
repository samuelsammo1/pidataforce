# PiDataForce - Human Intelligence. Better AI. Powered by Pi.

A decentralized human-powered AI data marketplace on the Pi Network.

## Architecture Overview

- **Frontend**: React 18 + TypeScript + Tailwind CSS (Vite)
- **Backend**: Python 3.10+ + FastAPI + SQLAlchemy 2.0 + PostgreSQL
- **Migrations**: Alembic
- **Testing**: Vitest (Frontend), Pytest (Backend)
- **Auth**: Pi Network SDK (Phase 2)

## Prerequisites

- **Node.js** 18+ (with npm)
- **Python** 3.10+
- **PostgreSQL** 14+
- **Git** for Windows

## Project Structure

```
pidataforce/
├── frontend/                 # React + TypeScript + Tailwind
│   ├── src/
│   │   ├── api/             # API clients & types
│   │   ├── components/      # Shared UI components
│   │   ├── features/        # Domain-specific features
│   │   ├── hooks/           # Custom React hooks
│   │   ├── layouts/         # Page layouts
│   │   ├── lib/             # Utilities
│   │   └── types/           # TypeScript interfaces
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/                  # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/v1/         # Versioned API endpoints
│   │   ├── core/           # Config & security
│   │   ├── db/
│   │   │   ├── models/     # SQLAlchemy models
│   │   │   └── session.py  # DB session
│   │   ├── services/       # Business logic
│   │   ├── workers/        # Background tasks (Celery - Phase 5)
│   │   └── tests/          # Pytest tests
│   ├── migrations/         # Alembic migrations
│   ├── alembic.ini
│   └── pyproject.toml
├── .pi-onboard.json        # Pi App registration
└── README.md
```

## Quick Start (Windows)

### 1. Clone and Navigate

```powershell
git clone <repository-url>
cd pidataforce
```

### 2. Backend Setup

```powershell
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
# Edit .env with your database credentials

# Run migrations (requires running PostgreSQL)
alembic upgrade head

# Start backend server
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup (new terminal)

```powershell
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000` (proxied to backend at `http://localhost:8000`).

### 4. Database Setup

Ensure PostgreSQL is running and create the database:

```powershell
# Using psql or pgAdmin
CREATE DATABASE pidataforce;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE pidataforce TO postgres;
```

Or use Docker:

```powershell
docker run --name postgres-pidataforce -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=pidataforce -p 5432:5432 -d postgres:15
```

## Environment Variables

### Backend (`.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+psycopg2://postgres:postgres@localhost:5432/pidataforce` |
| `SECRET_KEY` | JWT secret key | **Required** - change in production |
| `PI_APP_ID` | Pi Network App ID | `6b0c8250ea735bb5a10b4f00` |
| `FRONTEND_URL` | Frontend origin for CORS | `http://localhost:3000` |

## Running Tests

### Backend Tests

```powershell
cd backend
venv\Scripts\activate
pytest -v
```

### Frontend Tests

```powershell
cd frontend
npm test
```

## Development

### Database Migrations

```powershell
cd backend
venv\Scripts\activate

# Create new migration after model changes
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Code Quality

```powershell
# Backend
cd backend
pip install ruff
ruff check .
ruff format .

# Frontend
cd frontend
npm run lint
npx prettier --write .
```

## API Documentation

When the backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Pi Network Integration

Pi app registered:
- **App ID**: `6b0c8250ea735bb5a10b4f00`
- **Network**: Testnet (Staging)
- **Sandbox URL**: https://sandbox.minepi.com/mobile-app-ui/app/pidataforce-ywfb
- **Developers Console**: https://developers.minepi.com/devconsole/my-apps/6b0c8250ea735bb5a10b4f00

### CSP Requirements for Sandbox

The frontend must serve these headers for Pi Sandbox iframe embedding:

```
Content-Security-Policy:
  frame-ancestors 'self' https://*.pinet.com https://*.minepi.com;
  connect-src 'self' https://api.minepi.com;
```

## License

MIT License - see LICENSE file for details.
# Skillentia Modular AI Tutor Platform

Skillentia is a tenant-based SaaS platform for AI learning modules. IELTS is the first module and includes Reading, Writing, Listening, Speaking, and Avatar Coach experiences.

## Architecture

- `app/` - Next.js 14 App Router frontend
- `backend-api/` - FastAPI platform and module API
- `agents/` - LiveKit voice/avatar agents
- `database/` - MySQL schema and seed files
- `docs/` - architecture, API, database, deployment, and module guides

## Setup

Install frontend dependencies:

```bash
npm install
```

Create environment files:

```bash
copy .env.local.example .env.local
copy backend-api\.env.example backend-api\.env
copy agents\.env.local.example agents\.env.local
```

Create and seed the database:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS ai_avatar CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u root -p ai_avatar < database/schema.sql
mysql -u root -p ai_avatar < database/seed.sql
```

Run the backend:

```bash
cd backend-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
```

Run the frontend:

```bash
npm run dev
```

Run agents:

```bash
cd agents
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python agent_voice.py
```

## Key Routes

- `/dashboard`
- `/modules`
- `/modules/ielts`
- `/modules/ielts/reading`
- `/modules/ielts/writing`
- `/modules/ielts/listening`
- `/modules/ielts/speaking`
- `/modules/ielts/avatar-coach`
- `/users`
- `/reports`
- `/usage`
- `/settings`

## API

- `GET /health`
- `GET /api/platform/health`
- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/platform/modules/enabled`
- `POST /api/livekit/token`
- `POST /api/modules/ielts/reading/generate-test`

## Troubleshooting

- If login works but `/modules` is empty, confirm `database/seed.sql` was imported and the organization has IELTS enabled.
- If protected IELTS APIs return 403, confirm the JWT user belongs to an organization with module slug `ielts` enabled.
- If LiveKit fails, verify `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET` in both frontend and backend env files.
- If `npm` is blocked in PowerShell, use `npm.cmd`.

# Modular AI Tutor Platform API

This service unifies:
- IELTS Reading backend (`/api/modules/ielts/reading/*`)
- IELTS Writing backend (`/api/modules/ielts/writing/*`)
- IELTS Listening backend (`/api/modules/ielts/listening/*`)
- LiveKit token minting (`/getToken`)

Auth is now included here (`/api/auth/*`). The old Node auth backend (`/backend`) is no longer required.
Legacy IELTS routes such as `/reading/*`, `/writing/*`, and `/listening/*` remain registered as aliases during migration.

## Run

```bash
cd backend-api
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

# start
uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
```

## Endpoints

- `GET /health` (ok)
- Auth:
  - `POST /api/auth/signup`
  - `POST /api/auth/login`
  - `GET /api/auth/me` (Bearer token)
- Reading:
  - `POST /api/modules/ielts/reading/generate-test`
  - `POST /api/modules/ielts/reading/generate-questions`
  - `POST /api/modules/ielts/reading/submit`
  - `GET /api/modules/ielts/reading/results/{userId}/latest`
  - `POST /api/modules/ielts/reading/feedback`
- Writing:
  - `GET /api/modules/ielts/writing/question?taskType=task1|task2`
  - `POST /api/modules/ielts/writing/score`
- Listening:
  - `GET /api/modules/ielts/listening/passage?sectionType=section1|section2|section3|section4`
  - `POST /api/modules/ielts/listening/score`
- LiveKit:
  - `GET /getToken?identity=...&name=...&room=...`


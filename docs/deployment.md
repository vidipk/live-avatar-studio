# Deployment

## Frontend

Set `NEXT_PUBLIC_API_BASE_URL` to the FastAPI URL and provide LiveKit server env vars for local Next.js API routes.

## Backend

Run FastAPI on port `8003` or set the platform port in process configuration. Configure MySQL, JWT secret, OpenAI, and LiveKit credentials.

## Agents

Run agents from `agents/` with LiveKit and provider credentials. Module-specific IELTS entrypoints live in `agents/modules/ielts/`.

## Security Checklist

- Use strong `JWT_SECRET`.
- Do not expose backend secrets to the browser.
- Import schema and seed before first signup.
- Restrict CORS origins in production.
- Rotate LiveKit/OpenAI/provider keys if they were shared.

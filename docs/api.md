# API

## Auth

- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/auth/me`

JWTs include `user_id`, `email`, `organization_id`, and `role`.

## Platform

- `GET /api/platform/health`
- `GET /api/platform/organizations`
- `POST /api/platform/organizations`
- `GET /api/platform/users`
- `POST /api/platform/users`
- `GET /api/platform/modules`
- `GET /api/platform/modules/enabled`
- `GET /api/platform/subscriptions/current`
- `GET /api/platform/usage/summary`
- `GET /api/platform/usage/logs`

## IELTS

- `/api/modules/ielts/reading/*`
- `/api/modules/ielts/writing/*`
- `/api/modules/ielts/listening/*`

## LiveKit

- `POST /api/livekit/token`
- `POST /api/livekit/dispatch-agent`
- `POST /api/livekit/recording/start`
- `POST /api/livekit/recording/stop`

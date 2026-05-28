# Architecture

Skillentia is a tenant-based modular SaaS platform. Organizations own users, subscriptions, enabled modules, usage, and module data. IELTS is the first module.

## Applications

- `app/`: Next.js App Router frontend and local LiveKit helper routes.
- `backend-api/`: FastAPI platform API, auth, tenant enforcement, and IELTS APIs.
- `agents/`: LiveKit agents and avatar provider integrations.

## Tenant Model

Tenant context is resolved from the JWT, not from frontend request bodies. Protected APIs use `get_current_user`, `require_role(...)`, and `require_module_enabled(...)`.

## Module Model

Modules are registered in `modules`. Tenant access is controlled by `organization_modules`. IELTS routes are exposed under `/api/modules/ielts/*`.

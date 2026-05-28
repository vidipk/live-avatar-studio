# Module Development Guide

1. Add a row to `modules` with a stable slug.
2. Create backend routes under `backend-api/app/modules/{slug}`.
3. Protect routes with `require_module_enabled("{slug}")`.
4. Store tenant data with `organization_id` and `user_id`.
5. Add frontend routes under `app/modules/{slug}`.
6. Show the module on `/modules` through `/api/platform/modules/enabled`.
7. Add module-specific agents under `agents/modules/{slug}` if real-time coaching is needed.

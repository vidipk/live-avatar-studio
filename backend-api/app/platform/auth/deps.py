from typing import Callable

from fastapi import Depends, Header, HTTPException

from app.platform.auth.db import get_conn
from app.platform.auth.security import decode_token_payload
from app.platform.auth.security import decode_token

SUPER_ADMIN = "SUPER_ADMIN"
ORG_ADMIN = "ORG_ADMIN"
TEACHER = "TEACHER"
STUDENT = "STUDENT"
ROLES = {SUPER_ADMIN, ORG_ADMIN, TEACHER, STUDENT}


def get_current_user_id(authorization: str | None = Header(default=None)) -> int:
    return int(get_current_user(authorization)["id"])


def _token_payload(authorization: str | None) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = authorization.split(" ", 1)[1].strip()
    try:
        return decode_token_payload(token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    payload = _token_payload(authorization)
    user_id = int(payload["user_id"])
    organization_id = payload.get("organization_id")

    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT u.id, u.email, u.full_name, u.status,
                   ou.organization_id, ou.role,
                   o.name AS organization_name
            FROM users u
            LEFT JOIN organization_users ou
              ON ou.user_id = u.id
             AND (%s IS NULL OR ou.organization_id = %s)
            LEFT JOIN organizations o ON o.id = ou.organization_id
            WHERE u.id = %s
            ORDER BY ou.id ASC
            LIMIT 1
            """,
            (organization_id, organization_id, user_id),
        )
        user = cur.fetchone()

    if not user or user.get("status") == "disabled":
        raise HTTPException(status_code=401, detail="Unauthorized")

    role = payload.get("role") or user.get("role")
    org_id = payload.get("organization_id") or user.get("organization_id")
    if not role:
        raise HTTPException(status_code=403, detail="No organization role assigned")

    return {
        "id": int(user["id"]),
        "email": user["email"],
        "full_name": user.get("full_name"),
        "organization_id": int(org_id) if org_id is not None else None,
        "organization_name": user.get("organization_name"),
        "role": role,
    }


def get_current_organization(current_user: dict = Depends(get_current_user)) -> dict:
    org_id = current_user.get("organization_id")
    if not org_id:
        raise HTTPException(status_code=403, detail="No organization selected")

    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM organizations WHERE id = %s", (org_id,))
        org = cur.fetchone()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


def require_role(*allowed_roles: str) -> Callable:
    allowed = set(allowed_roles)

    def dependency(current_user: dict = Depends(get_current_user)) -> dict:
        role = current_user.get("role")
        if role == SUPER_ADMIN or role in allowed:
            return current_user
        raise HTTPException(status_code=403, detail="Insufficient role")

    return dependency


def require_module_enabled(module_slug: str) -> Callable:
    def dependency(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") == SUPER_ADMIN:
            return current_user

        org_id = current_user.get("organization_id")
        if not org_id:
            raise HTTPException(status_code=403, detail="No organization selected")

        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT om.id
                FROM organization_modules om
                JOIN modules m ON m.id = om.module_id
                WHERE om.organization_id = %s
                  AND m.slug = %s
                  AND m.status = 'active'
                  AND om.enabled = 1
                LIMIT 1
                """,
                (org_id, module_slug),
            )
            row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=403, detail=f"Module '{module_slug}' is not enabled")
        return current_user

    return dependency

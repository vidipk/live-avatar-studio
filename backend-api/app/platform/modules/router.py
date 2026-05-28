from fastapi import APIRouter, Depends, HTTPException

from app.platform.auth.db import get_conn
from app.platform.auth.deps import ORG_ADMIN, SUPER_ADMIN, get_current_user, require_role

router = APIRouter(prefix="/api/platform", tags=["platform-modules"])


@router.get("/modules")
def list_modules(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM modules ORDER BY name")
        return cur.fetchall()


@router.get("/modules/enabled")
def list_enabled_modules(current_user: dict = Depends(get_current_user)):
    if current_user["role"] == SUPER_ADMIN and not current_user.get("organization_id"):
        return list_modules(current_user)
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT m.*
            FROM organization_modules om
            JOIN modules m ON m.id = om.module_id
            WHERE om.organization_id = %s AND om.enabled = 1 AND m.status = 'active'
            ORDER BY m.name
            """,
            (current_user["organization_id"],),
        )
        return cur.fetchall()


def _can_manage_org(current_user: dict, org_id: int) -> bool:
    return current_user["role"] == SUPER_ADMIN or int(current_user.get("organization_id") or 0) == int(org_id)


@router.post("/organizations/{org_id}/modules/{module_id}/enable")
def enable_module(
    org_id: int,
    module_id: int,
    current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN)),
):
    if not _can_manage_org(current_user, org_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            INSERT INTO organization_modules (organization_id, module_id, enabled)
            VALUES (%s, %s, 1)
            ON DUPLICATE KEY UPDATE enabled = 1
            """,
            (org_id, module_id),
        )
        conn.commit()
    return {"organization_id": org_id, "module_id": module_id, "enabled": True}


@router.post("/organizations/{org_id}/modules/{module_id}/disable")
def disable_module(
    org_id: int,
    module_id: int,
    current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN)),
):
    if not _can_manage_org(current_user, org_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "UPDATE organization_modules SET enabled = 0 WHERE organization_id = %s AND module_id = %s",
            (org_id, module_id),
        )
        conn.commit()
    return {"organization_id": org_id, "module_id": module_id, "enabled": False}

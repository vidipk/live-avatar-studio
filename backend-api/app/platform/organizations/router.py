from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.platform.auth.db import get_conn
from app.platform.auth.deps import ORG_ADMIN, SUPER_ADMIN, get_current_user, require_role

router = APIRouter(prefix="/api/platform/organizations", tags=["platform-organizations"])


class OrganizationCreate(BaseModel):
    name: str
    status: str = "active"


class OrganizationUpdate(BaseModel):
    name: str | None = None
    status: str | None = None


def _can_access_org(user: dict, org_id: int) -> bool:
    return user["role"] == SUPER_ADMIN or int(user.get("organization_id") or 0) == int(org_id)


@router.get("")
def list_organizations(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if current_user["role"] == SUPER_ADMIN:
            cur.execute("SELECT * FROM organizations ORDER BY created_at DESC, id DESC")
        else:
            cur.execute("SELECT * FROM organizations WHERE id = %s", (current_user["organization_id"],))
        return cur.fetchall()


@router.post("")
def create_organization(
    body: OrganizationCreate,
    current_user: dict = Depends(require_role(SUPER_ADMIN)),
):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "INSERT INTO organizations (name, status) VALUES (%s, %s)",
            (body.name, body.status),
        )
        conn.commit()
        org_id = int(cur.lastrowid)
        cur.execute("SELECT * FROM organizations WHERE id = %s", (org_id,))
        return cur.fetchone()


@router.get("/{org_id}")
def get_organization(org_id: int, current_user: dict = Depends(get_current_user)):
    if not _can_access_org(current_user, org_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM organizations WHERE id = %s", (org_id,))
        org = cur.fetchone()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


@router.patch("/{org_id}")
def update_organization(
    org_id: int,
    body: OrganizationUpdate,
    current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN)),
):
    if not _can_access_org(current_user, org_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    fields = []
    values = []
    if body.name is not None:
        fields.append("name = %s")
        values.append(body.name)
    if body.status is not None:
        fields.append("status = %s")
        values.append(body.status)
    if not fields:
        return get_organization(org_id, current_user)

    values.append(org_id)
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"UPDATE organizations SET {', '.join(fields)} WHERE id = %s", tuple(values))
        conn.commit()
    return get_organization(org_id, current_user)

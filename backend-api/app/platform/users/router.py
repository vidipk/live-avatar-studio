from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr

from app.platform.auth.db import get_conn
from app.platform.auth.deps import ORG_ADMIN, SUPER_ADMIN, get_current_user, require_role
from app.platform.auth.security import hash_password

router = APIRouter(prefix="/api/platform/users", tags=["platform-users"])


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None
    role: str = "STUDENT"
    organization_id: int | None = None


class UserUpdate(BaseModel):
    full_name: str | None = None
    role: str | None = None
    status: str | None = None


def _target_org(current_user: dict, requested_org_id: int | None = None) -> int:
    if current_user["role"] == SUPER_ADMIN and requested_org_id:
        return int(requested_org_id)
    org_id = current_user.get("organization_id")
    if not org_id:
        raise HTTPException(status_code=403, detail="No organization selected")
    return int(org_id)


@router.get("")
def list_users(current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN))):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if current_user["role"] == SUPER_ADMIN:
            cur.execute(
                """
                SELECT u.id, u.email, u.full_name, u.status, ou.organization_id, ou.role
                FROM users u
                LEFT JOIN organization_users ou ON ou.user_id = u.id
                ORDER BY u.created_at DESC, u.id DESC
                """
            )
        else:
            cur.execute(
                """
                SELECT u.id, u.email, u.full_name, u.status, ou.organization_id, ou.role
                FROM organization_users ou
                JOIN users u ON u.id = ou.user_id
                WHERE ou.organization_id = %s
                ORDER BY u.created_at DESC, u.id DESC
                """,
                (current_user["organization_id"],),
            )
        return cur.fetchall()


@router.post("")
def create_user(body: UserCreate, current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN))):
    org_id = _target_org(current_user, body.organization_id)
    role = body.role
    if current_user["role"] != SUPER_ADMIN and role == SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="ORG_ADMIN cannot create SUPER_ADMIN users")

    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id FROM users WHERE email = %s", (body.email,))
        existing = cur.fetchone()
        if existing:
            user_id = int(existing["id"])
        else:
            cur.execute(
                "INSERT INTO users (email, password_hash, full_name, status) VALUES (%s, %s, %s, 'active')",
                (body.email, hash_password(body.password), body.full_name),
            )
            user_id = int(cur.lastrowid)

        cur.execute(
            """
            INSERT INTO organization_users (organization_id, user_id, role, status)
            VALUES (%s, %s, %s, 'active')
            ON DUPLICATE KEY UPDATE role = VALUES(role), status = 'active'
            """,
            (org_id, user_id, role),
        )
        conn.commit()
    return get_user(user_id, current_user)


@router.get("/{user_id}")
def get_user(user_id: int, current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if current_user["role"] == SUPER_ADMIN:
            cur.execute(
                """
                SELECT u.id, u.email, u.full_name, u.status, ou.organization_id, ou.role
                FROM users u
                LEFT JOIN organization_users ou ON ou.user_id = u.id
                WHERE u.id = %s
                LIMIT 1
                """,
                (user_id,),
            )
        else:
            cur.execute(
                """
                SELECT u.id, u.email, u.full_name, u.status, ou.organization_id, ou.role
                FROM organization_users ou
                JOIN users u ON u.id = ou.user_id
                WHERE u.id = %s AND ou.organization_id = %s
                LIMIT 1
                """,
                (user_id, current_user["organization_id"]),
            )
        user = cur.fetchone()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if current_user["role"] == "STUDENT" and int(current_user["id"]) != int(user_id):
        raise HTTPException(status_code=403, detail="Forbidden")
    return user


@router.patch("/{user_id}")
def update_user(
    user_id: int,
    body: UserUpdate,
    current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN)),
):
    target = get_user(user_id, current_user)
    if current_user["role"] != SUPER_ADMIN and body.role == SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="ORG_ADMIN cannot assign SUPER_ADMIN")

    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if body.full_name is not None or body.status is not None:
            fields = []
            values = []
            if body.full_name is not None:
                fields.append("full_name = %s")
                values.append(body.full_name)
            if body.status is not None:
                fields.append("status = %s")
                values.append(body.status)
            values.append(user_id)
            cur.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = %s", tuple(values))
        if body.role is not None:
            cur.execute(
                "UPDATE organization_users SET role = %s WHERE user_id = %s AND organization_id = %s",
                (body.role, user_id, target["organization_id"]),
            )
        conn.commit()
    return get_user(user_id, current_user)

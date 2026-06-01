from fastapi import APIRouter, Depends, HTTPException
import re
import time

from app.platform.auth.db import get_conn
from app.platform.auth.deps import get_current_user, get_current_user_id
from app.platform.auth.schemas import (
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserOut,
)
from app.platform.auth.security import create_access_token, hash_password, verify_password


router = APIRouter(prefix="/api/auth", tags=["auth"])

def _slugify(value: str) -> str:
    value = (value or "organization").strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return value or f"organization-{int(time.time())}"


def _unique_org_slug(cur, org_name: str) -> str:
    base_slug = _slugify(org_name)
    slug = base_slug
    counter = 1

    while True:
        cur.execute("SELECT id FROM organizations WHERE slug = %s LIMIT 1", (slug,))
        existing = cur.fetchone()
        if not existing:
            return slug

        counter += 1
        slug = f"{base_slug}-{counter}"


def _org_name_from_email(email: str) -> str:
    domain = email.split("@", 1)[-1] if "@" in email else "organization"
    return domain.split(".", 1)[0].replace("-", " ").replace("_", " ").title() or "Organization"
    

def _ensure_default_plan_and_module(cur) -> tuple[int, int]:
    cur.execute(
        """
        INSERT INTO plans (slug, name, monthly_price_cents, limits_json, status)
        VALUES ('starter', 'Starter', 0, JSON_OBJECT('included_ai_tokens', 100000), 'active')
        ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status)
        """
    )
    cur.execute("SELECT id FROM plans WHERE slug = 'starter'")
    plan_id = int(cur.fetchone()["id"])

    cur.execute(
        """
        INSERT INTO modules (slug, name, status)
        VALUES ('ielts', 'IELTS AI Tutor', 'active')
        ON DUPLICATE KEY UPDATE name = VALUES(name), status = VALUES(status)
        """
    )
    cur.execute("SELECT id FROM modules WHERE slug = 'ielts'")
    module_id = int(cur.fetchone()["id"])
    return plan_id, module_id

def _create_org_for_user(cur, email: str, user_id: int, org_name: str | None) -> dict:
    plan_id, module_id = _ensure_default_plan_and_module(cur)

    organization_name = org_name or _org_name_from_email(email)
    organization_slug = _unique_org_slug(cur, organization_name)

    cur.execute(
        """
        INSERT INTO organizations (name, slug, status)
        VALUES (%s, %s, 'active')
        """,
        (organization_name, organization_slug),
    )

    organization_id = int(cur.lastrowid)

    cur.execute(
        """
        INSERT INTO organization_users (organization_id, user_id, role, status)
        VALUES (%s, %s, 'ORG_ADMIN', 'active')
        """,
        (organization_id, user_id),
    )

    cur.execute(
        """
        INSERT INTO subscriptions (organization_id, plan_id, status)
        VALUES (%s, %s, 'active')
        """,
        (organization_id, plan_id),
    )

    cur.execute(
        """
        INSERT INTO organization_modules (organization_id, module_id, enabled)
        VALUES (%s, %s, 1)
        ON DUPLICATE KEY UPDATE enabled = 1
        """,
        (organization_id, module_id),
    )

    return {
        "organization_id": organization_id,
        "organization_name": organization_name,
        "role": "ORG_ADMIN",
    }

def _get_primary_membership(cur, user_id: int) -> dict | None:
    cur.execute(
        """
        SELECT ou.organization_id, ou.role, o.name AS organization_name
        FROM organization_users ou
        JOIN organizations o ON o.id = ou.organization_id
        WHERE ou.user_id = %s AND ou.status = 'active'
        ORDER BY FIELD(ou.role, 'SUPER_ADMIN', 'ORG_ADMIN', 'TEACHER', 'STUDENT'), ou.id
        LIMIT 1
        """,
        (user_id,),
    )
    return cur.fetchone()


@router.post("/signup", response_model=TokenResponse)
def signup(body: SignupRequest):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id FROM users WHERE email = %s", (body.email,))
        existing = cur.fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")

        pw_hash = hash_password(body.password)
        cur.execute(
            "INSERT INTO users (email, password_hash, full_name, status) VALUES (%s, %s, %s, 'active')",
            (body.email, pw_hash, body.full_name),
        )

        user_id = int(cur.lastrowid)
        membership = _create_org_for_user(cur, body.email, user_id, body.organization_name)
        conn.commit()

        token = create_access_token(
            user_id,
            email=body.email,
            organization_id=membership["organization_id"],
            role=membership["role"],
        )

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user_id,
                "email": body.email,
                "full_name": body.full_name,
                **membership,
            },
        }


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email = %s", (body.email,))
        user = cur.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not verify_password(body.password, user.get("password_hash") or ""):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        user_id = int(user["id"])
        membership = _get_primary_membership(cur, user_id)
        if not membership:
            membership = _create_org_for_user(cur, user["email"], user_id, None)
            conn.commit()

        organization_id = int(membership["organization_id"]) if membership.get("organization_id") else None
        role = membership.get("role")

        token = create_access_token(
            user_id,
            email=user["email"],
            organization_id=organization_id,
            role=role,
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user_id,
                "email": user["email"],
                "full_name": user.get("full_name"),
                "organization_id": organization_id,
                "organization_name": membership.get("organization_name"),
                "role": role,
            },
        }


@router.get("/me", response_model=UserOut)
def me(current_user: dict = Depends(get_current_user)):
    return current_user

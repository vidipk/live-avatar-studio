from fastapi import APIRouter, Depends

from app.platform.auth.db import get_conn
from app.platform.auth.deps import get_current_user

router = APIRouter(prefix="/api/platform/subscriptions", tags=["platform-subscriptions"])


@router.get("/current")
def current_subscription(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT s.*, p.slug AS plan_slug, p.name AS plan_name, p.limits_json
            FROM subscriptions s
            JOIN plans p ON p.id = s.plan_id
            WHERE s.organization_id = %s AND s.status IN ('active', 'trialing')
            ORDER BY s.created_at DESC, s.id DESC
            LIMIT 1
            """,
            (current_user["organization_id"],),
        )
        return cur.fetchone()

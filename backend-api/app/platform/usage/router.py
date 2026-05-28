from fastapi import APIRouter, Depends

from app.platform.auth.db import get_conn
from app.platform.auth.deps import ORG_ADMIN, SUPER_ADMIN, get_current_user, require_role

router = APIRouter(prefix="/api/platform/usage", tags=["platform-usage"])


@router.get("/summary")
def usage_summary(current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN))):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if current_user["role"] == SUPER_ADMIN:
            cur.execute(
                """
                SELECT organization_id, module_slug, COUNT(*) AS requests,
                       COALESCE(SUM(total_tokens), 0) AS total_tokens,
                       COALESCE(SUM(cost_cents), 0) AS cost_cents
                FROM ai_usage_logs
                GROUP BY organization_id, module_slug
                ORDER BY organization_id, module_slug
                """
            )
        else:
            cur.execute(
                """
                SELECT organization_id, module_slug, COUNT(*) AS requests,
                       COALESCE(SUM(total_tokens), 0) AS total_tokens,
                       COALESCE(SUM(cost_cents), 0) AS cost_cents
                FROM ai_usage_logs
                WHERE organization_id = %s
                GROUP BY organization_id, module_slug
                ORDER BY module_slug
                """,
                (current_user["organization_id"],),
            )
        return cur.fetchall()


@router.get("/logs")
def usage_logs(current_user: dict = Depends(require_role(SUPER_ADMIN, ORG_ADMIN))):
    with get_conn() as conn:
        cur = conn.cursor(dictionary=True)
        if current_user["role"] == SUPER_ADMIN:
            cur.execute("SELECT * FROM ai_usage_logs ORDER BY created_at DESC, id DESC LIMIT 200")
        else:
            cur.execute(
                "SELECT * FROM ai_usage_logs WHERE organization_id = %s ORDER BY created_at DESC, id DESC LIMIT 200",
                (current_user["organization_id"],),
            )
        return cur.fetchall()

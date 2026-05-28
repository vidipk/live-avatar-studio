from __future__ import annotations

import json
from typing import Any


def build_room_metadata(
    *,
    organization_id: str | int | None,
    user_id: str | int | None,
    skill: str,
    attempt_id: str | None = None,
    module_slug: str = "ielts",
    extra: dict[str, Any] | None = None,
) -> str:
    payload = {
        "organization_id": organization_id,
        "user_id": user_id,
        "module_slug": module_slug,
        "skill": skill,
        "attempt_id": attempt_id,
        **(extra or {}),
    }
    return json.dumps({k: v for k, v in payload.items() if v is not None})

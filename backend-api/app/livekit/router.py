from __future__ import annotations

import json
import os
import time
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from livekit import api as lk_api

from app.platform.auth.db import get_conn
from app.platform.auth.deps import get_current_user, require_module_enabled

router = APIRouter(prefix="/api/livekit", tags=["livekit"])


class TokenRequest(BaseModel):
    skill: str = "speaking"
    room: str | None = None
    attempt_id: str | None = None
    participant_name: str | None = None


class DispatchRequest(BaseModel):
    room: str
    agent_name: str | None = None
    skill: str = "speaking"
    attempt_id: str | None = None
    metadata: dict[str, Any] | None = None


class RecordingRequest(BaseModel):
    room: str
    attempt_id: str | None = None
    metadata: dict[str, Any] | None = None


def _room_name(skill: str, user: dict) -> str:
    return f"ielts-{skill}-{user.get('organization_id')}-{user.get('id')}-{int(time.time())}"


def _create_speaking_attempt(user: dict, room: str, metadata: dict[str, Any] | None = None) -> int | None:
    try:
        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                INSERT INTO ielts_attempts (organization_id, user_id, skill, status, metadata_json)
                VALUES (%s, %s, 'speaking', 'started', %s)
                """,
                (
                    user.get("organization_id"),
                    user.get("id"),
                    json.dumps({"room": room, **(metadata or {})}),
                ),
            )
            conn.commit()
            return int(cur.lastrowid)
    except Exception:
        return None


def _save_speaking_metadata(user: dict, body: RecordingRequest, status: str) -> None:
    try:
        with get_conn() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                INSERT INTO ielts_speaking_attempts
                  (organization_id, user_id, attempt_id, room_name, payload_json)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    user.get("organization_id"),
                    user.get("id"),
                    body.attempt_id,
                    body.room,
                    json.dumps({"status": status, **(body.metadata or {})}),
                ),
            )
            conn.commit()
    except Exception:
        pass


@router.post("/token")
def create_token(body: TokenRequest, current_user: dict = Depends(require_module_enabled("ielts"))):
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    livekit_url = os.getenv("LIVEKIT_URL")
    if not api_key or not api_secret or not livekit_url:
        raise HTTPException(status_code=500, detail="LiveKit is not configured")

    skill = body.skill or "speaking"
    room = body.room or _room_name(skill, current_user)
    attempt_id = body.attempt_id
    if skill == "speaking" and not attempt_id:
        created_attempt_id = _create_speaking_attempt(current_user, room)
        attempt_id = str(created_attempt_id or uuid.uuid4().hex)

    metadata = {
        "organization_id": current_user.get("organization_id"),
        "user_id": current_user.get("id"),
        "module_slug": "ielts",
        "skill": skill,
        "attempt_id": attempt_id,
    }
    token = (
        lk_api.AccessToken(api_key, api_secret)
        .with_identity(str(current_user.get("id")))
        .with_name(body.participant_name or current_user.get("full_name") or current_user.get("email") or "Learner")
        .with_metadata(json.dumps(metadata))
        .with_grants(lk_api.VideoGrants(room_join=True, room=room, can_publish=True, can_subscribe=True))
    )
    return {"token": token.to_jwt(), "room": room, "url": livekit_url, "metadata": metadata}


@router.post("/dispatch-agent")
def dispatch_agent(body: DispatchRequest, current_user: dict = Depends(require_module_enabled("ielts"))):
    metadata = {
        "organization_id": current_user.get("organization_id"),
        "user_id": current_user.get("id"),
        "module_slug": "ielts",
        "skill": body.skill,
        "attempt_id": body.attempt_id,
        **(body.metadata or {}),
    }
    # Python SDK dispatch support differs by version. Keep this endpoint stable and let
    # the existing Next.js LiveKit dispatch route perform dispatch where needed.
    return {"success": True, "room": body.room, "agent_name": body.agent_name, "metadata": metadata}


@router.post("/recording/start")
def recording_start(body: RecordingRequest, current_user: dict = Depends(get_current_user)):
    _save_speaking_metadata(current_user, body, "recording_started")
    return {"success": True, "room": body.room}


@router.post("/recording/stop")
def recording_stop(body: RecordingRequest, current_user: dict = Depends(get_current_user)):
    _save_speaking_metadata(current_user, body, "recording_stopped")
    return {"success": True, "room": body.room}

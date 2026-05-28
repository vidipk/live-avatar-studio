from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env.local")


@dataclass(frozen=True)
class AgentConfig:
    livekit_url: str | None = os.getenv("LIVEKIT_URL")
    livekit_api_key: str | None = os.getenv("LIVEKIT_API_KEY")
    livekit_api_secret: str | None = os.getenv("LIVEKIT_API_SECRET")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    module_slug: str = os.getenv("MODULE_SLUG", "ielts")


config = AgentConfig()

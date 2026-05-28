"""IELTS listening LiveKit agent entrypoint.

This module is intentionally thin so the existing root-level agent keeps
working while new deployments can target a module-specific path.
"""

from agent_listening import *  # noqa: F401,F403

"""
Session logging.

Every session is a JSON-lines file under ~/.devmate/sessions/:
one JSON object per event (message, tool_call, tool_result, permission).

This is the local memory for v1. MongoDB Atlas can ingest the same
event shapes later without changing the agent.
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path
from typing import Any

from .config import SESSIONS_DIR

MAX_EVENTS_PER_SESSION = 100_000


class SessionLog:
    """Append-only log of everything that happens in one session."""

    def __init__(self, session_id: str | None = None):
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.session_id = session_id or stamp
        self.path: Path = SESSIONS_DIR / f"{self.session_id}.jsonl"
        self._events = 0

    def log(self, event_type: str, data: dict[str, Any]) -> None:
        """Append one event; silently stops after the hard cap."""
        if self._events >= MAX_EVENTS_PER_SESSION:
            return
        event = {
            "ts": _dt.datetime.now().isoformat(timespec="seconds"),
            "type": event_type,
            **data,
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, default=str) + "\n")
        self._events += 1

    # convenience wrappers
    def user_message(self, text: str) -> None:
        self.log("user_message", {"text": text})

    def assistant_message(self, text: str) -> None:
        self.log("assistant_message", {"text": text})

    def tool_call(self, name: str, args: dict) -> None:
        self.log("tool_call", {"name": name, "args": args})

    def tool_result(self, name: str, result: str) -> None:
        # keep logs small; the full result already went to the model
        self.log("tool_result", {"name": name, "result": result[:2000]})

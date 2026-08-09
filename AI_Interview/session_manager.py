from __future__ import annotations

from threading import RLock
from typing import Any


class SessionManager:
    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, Any]] = {}
        self._lock = RLock()

    def create(self, session_id: str, state: dict[str, Any]) -> None:
        with self._lock:
            if session_id in self._sessions:
                raise ValueError("This sessionId already exists. Use a new sessionId to start over.")
            self._sessions[session_id] = state

    def get(self, session_id: str) -> dict[str, Any] | None:
        with self._lock:
            return self._sessions.get(session_id)

    def clear(self) -> None:
        with self._lock:
            self._sessions.clear()


sessions = SessionManager()

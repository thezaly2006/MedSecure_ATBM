from __future__ import annotations

import base64
import os
import time
from dataclasses import dataclass
from typing import Optional
from app.db import connect_db


@dataclass
class Session:
    token: str
    username: str
    role: str
    expires_at: float


class SessionStore:
    def __init__(self, ttl_seconds: int = 600) -> None:
        self.ttl_seconds = ttl_seconds

    def create_session(self, username: str, role: str) -> Session:
        raw = os.urandom(24)
        token = base64.urlsafe_b64encode(raw).decode('utf-8').rstrip('=')
        expires_at = time.time() + self.ttl_seconds
        with connect_db() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO sessions (token, username, role, expires_at) VALUES (?, ?, ?, ?)",
                (token, username, role, expires_at),
            )
            conn.commit()
        return Session(token=token, username=username, role=role, expires_at=expires_at)

    def get_session(self, token: str) -> Optional[Session]:
        now = time.time()
        with connect_db() as conn:
            row = conn.execute(
                "SELECT token, username, role, expires_at FROM sessions WHERE token = ?",
                (token,),
            ).fetchone()
            if not row:
                return None
            if now > float(row['expires_at']):
                conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
                conn.commit()
                return None
        return Session(token=row['token'], username=row['username'], role=row['role'], expires_at=float(row['expires_at']))

    def revoke_session(self, token: str) -> None:
        with connect_db() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()

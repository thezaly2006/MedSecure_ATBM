from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Dict
from app.db import connect_db


class AuditLog:
    def __init__(self, path: str | None = None) -> None:
        self.path = path

    def log_event(self, username: str, action: str, detail: str, request_id: str | None = None) -> None:
        timestamp = datetime.now(timezone.utc).isoformat()
        with connect_db() as conn:
            conn.execute(
                "INSERT INTO audit_log (timestamp, username, action, detail, request_id) VALUES (?, ?, ?, ?, ?)",
                (timestamp, username, action, detail, request_id),
            )
            conn.commit()

    def read_events(
        self,
        username: str | None = None,
        action: str | None = None,
        request_id: str | None = None,
    ) -> List[Dict[str, str]]:
        with connect_db() as conn:
            rows = conn.execute(
                "SELECT timestamp, username, action, detail, request_id FROM audit_log ORDER BY id ASC"
            ).fetchall()
        events = [
            {
                "timestamp": row['timestamp'],
                "username": row['username'],
                "action": row['action'],
                "detail": row['detail'],
                "request_id": row['request_id'],
            }
            for row in rows
        ]
        if username:
            events = [event for event in events if event['username'] == username]
        if action:
            events = [event for event in events if event['action'] == action]
        if request_id:
            events = [event for event in events if event['request_id'] == request_id]
        return events

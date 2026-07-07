from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional
from app.db import connect_db


@dataclass
class RecordEntry:
    record_id: str
    owner: str
    ciphertext_hex: str
    created_by: str
    created_at: str


class RecordStore:
    def __init__(self) -> None:
        pass

    def store_record(self, owner: str, ciphertext_hex: str, created_by: str) -> str:
        record_id = uuid.uuid4().hex
        created_at = datetime.now(timezone.utc).isoformat()
        with connect_db() as conn:
            conn.execute(
                "INSERT INTO records (record_id, owner, ciphertext_hex, created_by, created_at) VALUES (?, ?, ?, ?, ?)",
                (record_id, owner, ciphertext_hex, created_by, created_at),
            )
            conn.commit()
        return record_id

    def get_record(self, record_id: str) -> Optional[RecordEntry]:
        with connect_db() as conn:
            row = conn.execute(
                "SELECT record_id, owner, ciphertext_hex, created_by, created_at FROM records WHERE record_id = ?",
                (record_id,),
            ).fetchone()
        if not row:
            return None
        return RecordEntry(
            record_id=row['record_id'],
            owner=row['owner'],
            ciphertext_hex=row['ciphertext_hex'],
            created_by=row['created_by'],
            created_at=row['created_at'],
        )

    def list_records(self) -> List[RecordEntry]:
        with connect_db() as conn:
            rows = conn.execute(
                "SELECT record_id, owner, ciphertext_hex, created_by, created_at FROM records"
            ).fetchall()
        return [
            RecordEntry(
                record_id=row['record_id'],
                owner=row['owner'],
                ciphertext_hex=row['ciphertext_hex'],
                created_by=row['created_by'],
                created_at=row['created_at'],
            )
            for row in rows
        ]

    def delete_record(self, record_id: str) -> None:
        with connect_db() as conn:
            conn.execute("DELETE FROM records WHERE record_id = ?", (record_id,))
            conn.commit()

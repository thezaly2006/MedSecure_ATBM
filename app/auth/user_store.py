from __future__ import annotations

import bcrypt
from dataclasses import dataclass
from typing import Optional
from app.db import connect_db


@dataclass
class User:
    username: str
    password_hash: str
    role: str


class UserStore:
    def __init__(self) -> None:
        pass

    def create_user(self, username: str, password: str, role: str) -> User:
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        with connect_db() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role),
            )
            conn.commit()
        return User(username=username, password_hash=password_hash, role=role)

    def verify_password(self, username: str, password: str) -> bool:
        with connect_db() as conn:
            row = conn.execute(
                "SELECT password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if not row:
            return False
        return bcrypt.checkpw(password.encode('utf-8'), row['password_hash'].encode('utf-8'))

    def get_user(self, username: str) -> Optional[User]:
        with connect_db() as conn:
            row = conn.execute(
                "SELECT username, password_hash, role FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if not row:
            return None
        return User(username=row['username'], password_hash=row['password_hash'], role=row['role'])

from __future__ import annotations

import random
import time
from typing import Dict


class MFAService:
    def __init__(self) -> None:
        self._codes: Dict[str, Dict[str, object]] = {}

    def issue_code(self, username: str) -> str:
        code = f"{random.randint(100000, 999999)}"
        self._codes[username] = {"code": code, "expires_at": time.time() + 180}
        return code

    def verify_code(self, username: str, code: str) -> bool:
        entry = self._codes.get(username)
        if not entry:
            return False
        if time.time() > float(entry["expires_at"]):
            self._codes.pop(username, None)
            return False
        valid = str(entry["code"]) == code
        if valid:
            self._codes.pop(username, None)
        return valid

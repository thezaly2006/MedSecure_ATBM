from __future__ import annotations

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os


class RecordCrypto:
    def __init__(self, key: bytes | None = None) -> None:
        self._key = key or os.urandom(32)
        self._cipher = AESGCM(self._key)

    def encrypt(self, plaintext: str) -> bytes:
        nonce = os.urandom(12)
        data = plaintext.encode('utf-8')
        return nonce + self._cipher.encrypt(nonce, data, None)

    def decrypt(self, ciphertext: bytes) -> str:
        nonce = ciphertext[:12]
        payload = ciphertext[12:]
        return self._cipher.decrypt(nonce, payload, None).decode('utf-8')

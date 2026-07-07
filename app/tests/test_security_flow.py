from app.auth.user_store import UserStore
from app.auth.mfa import MFAService
from app.crypto.record_crypto import RecordCrypto
from app.logs.audit_log import AuditLog
from app.db import initialize_database


initialize_database()


def test_password_hash_and_verify():
    store = UserStore()
    user = store.create_user("doctor", "secret123", "doctor")
    assert user.username == "doctor"
    assert store.verify_password("doctor", "secret123") is True
    assert store.verify_password("doctor", "wrong") is False


def test_mfa_code_flow():
    mfa = MFAService()
    code = mfa.issue_code("doctor")
    assert mfa.verify_code("doctor", code) is True
    assert mfa.verify_code("doctor", code) is False


def test_record_crypto_detects_tampering():
    crypto = RecordCrypto(b"0123456789abcdef0123456789abcdef")
    cipher = crypto.encrypt("medical record")
    assert crypto.decrypt(cipher) == "medical record"

    tampered = bytearray(cipher)
    tampered[-1] = tampered[-1] ^ 1
    try:
        crypto.decrypt(bytes(tampered))
        assert False
    except Exception:
        assert True


def test_audit_log_records_events():
    log = AuditLog()
    log.log_event("doctor", "view_record", "access granted")
    events = log.read_events()
    assert any(event["action"] == "view_record" for event in events)

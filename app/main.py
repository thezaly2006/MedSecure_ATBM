from pathlib import Path
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from app.auth.session_store import SessionStore
from app.auth.user_store import UserStore
from app.auth.mfa import MFAService
from app.crypto.record_crypto import RecordCrypto
from app.db import initialize_database
from app.logs.audit_log import AuditLog
from app.records.record_store import RecordStore

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_TEMPLATE = BASE_DIR / "templates" / "index.html"
LOGIN_TEMPLATE = BASE_DIR / "templates" / "login.html"
RECORDS_TEMPLATE = BASE_DIR / "templates" / "records.html"
AUDIT_TEMPLATE = BASE_DIR / "templates" / "audit.html"

app = FastAPI(title="MedSecure")
initialize_database()
user_store = UserStore()
mfa_service = MFAService()
crypto = RecordCrypto(b"0123456789abcdef0123456789abcdef")
audit_log = AuditLog()
session_store = SessionStore(ttl_seconds=900)
record_store = RecordStore()


class LoginRequest(BaseModel):
    username: str
    password: str


class MFARequest(BaseModel):
    username: str
    code: str


class CreateRecordRequest(BaseModel):
    owner: str
    plain_text: str


class EncryptRequest(BaseModel):
    plain_text: str


class DecryptRequest(BaseModel):
    ciphertext: str


def get_authorization_token(authorization: str | None = Header(None)) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization scheme")
    return authorization.split(" ", 1)[1].strip()


def get_request_id(request: Request) -> str:
    request_id = request.headers.get("x-request-id")
    return request_id if request_id else str(uuid.uuid4())


def get_current_session(token: str = Depends(get_authorization_token)):
    session = session_store.get_session(token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session token")
    return session


def require_role(allowed_roles: list[str]):
    def dependency(session=Depends(get_current_session)):
        if session.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient role privileges")
        return session
    return dependency


# Seed sample users
user_store.create_user("doctor", "doctor123", "doctor")
user_store.create_user("archive", "archive123", "archive_staff")
user_store.create_user("auditor", "auditor123", "auditor")


@app.get("/", response_class=HTMLResponse)
async def index():
    with open(INDEX_TEMPLATE, "r", encoding="utf-8") as handle:
        return HTMLResponse(handle.read())

@app.get("/login", response_class=RedirectResponse)
async def login_redirect():
    return RedirectResponse(url="/signin")

@app.get("/signin", response_class=HTMLResponse)
async def signin_page():
    with open(LOGIN_TEMPLATE, "r", encoding="utf-8") as handle:
        return HTMLResponse(handle.read())

@app.get("/records", response_class=HTMLResponse)
async def records_page():
    with open(RECORDS_TEMPLATE, "r", encoding="utf-8") as handle:
        return HTMLResponse(handle.read())

@app.get("/audit", response_class=HTMLResponse)
async def audit_page():
    with open(AUDIT_TEMPLATE, "r", encoding="utf-8") as handle:
        return HTMLResponse(handle.read())


@app.post("/login")
def login(request: LoginRequest, request_id: str = Depends(get_request_id)):
    if not user_store.verify_password(request.username, request.password):
        audit_log.log_event(request.username, "login_failed", "invalid password", request_id=request_id)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    code = mfa_service.issue_code(request.username)
    audit_log.log_event(request.username, "login_success", "mfa required", request_id=request_id)
    return {"message": "MFA required", "otp": code}


@app.post("/verify-mfa")
def verify_mfa(request: MFARequest, request_id: str = Depends(get_request_id)):
    user = user_store.get_user(request.username)
    if not user or not mfa_service.verify_code(request.username, request.code):
        audit_log.log_event(request.username, "mfa_failed", "invalid mfa", request_id=request_id)
        raise HTTPException(status_code=401, detail="Invalid MFA code")

    session = session_store.create_session(request.username, user.role)
    audit_log.log_event(request.username, "mfa_success", "access granted", request_id=request_id)
    return {"message": "MFA verified", "token": session.token, "role": user.role}


@app.post("/logout")
def logout(session=Depends(get_current_session), request_id: str = Depends(get_request_id)):
    session_store.revoke_session(session.token)
    audit_log.log_event(session.username, "logout", "session revoked", request_id=request_id)
    return {"message": "Logged out"}


@app.post("/refresh-session")
def refresh_session(session=Depends(get_current_session), request_id: str = Depends(get_request_id)):
    new_session = session_store.create_session(session.username, session.role)
    session_store.revoke_session(session.token)
    audit_log.log_event(session.username, "refresh_session", "session refreshed", request_id=request_id)
    return {"message": "Session refreshed", "token": new_session.token, "expires_at": new_session.expires_at}


@app.get("/status")
def status():
    return {"status": "ok", "service": "MedSecure"}


@app.post("/records/create")
def create_record(request: CreateRecordRequest, session=Depends(require_role(["doctor", "archive_staff"])), request_id: str = Depends(get_request_id)):
    ciphertext_hex = crypto.encrypt(request.plain_text).hex()
    record_id = record_store.store_record(
        owner=request.owner,
        ciphertext_hex=ciphertext_hex,
        created_by=session.username,
    )
    audit_log.log_event(
        session.username,
        "create_record",
        f"stored record {record_id} for {request.owner}",
        request_id=request_id,
    )
    return {"record_id": record_id, "owner": request.owner}


@app.get("/records/list")
def list_records(session=Depends(require_role(["doctor", "archive_staff", "auditor"])), request_id: str = Depends(get_request_id)):
    records = record_store.list_records()
    if session.role == "doctor":
        records = [record for record in records if record.created_by == session.username]
    audit_log.log_event(
        session.username,
        "list_records",
        f"listed {len(records)} records",
        request_id=request_id,
    )

    return [
        {
            "record_id": record.record_id,
            "owner": record.owner,
            "created_by": record.created_by,
            "created_at": record.created_at,
        }
        for record in records
    ]


@app.get("/records/{record_id}")
def get_record(record_id: str, session=Depends(require_role(["doctor"])), request_id: str = Depends(get_request_id)):
    record = record_store.get_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    try:
        plaintext = crypto.decrypt(bytes.fromhex(record.ciphertext_hex))
        audit_log.log_event(
            session.username,
            "retrieve_record",
            f"decrypted record {record_id}",
            request_id=request_id,
        )
        return {"record_id": record.record_id, "owner": record.owner, "plaintext": plaintext}
    except Exception as exc:
        audit_log.log_event(
            session.username,
            "decrypt_failed",
            f"failed record {record_id}",
            request_id=request_id,
        )
        raise HTTPException(status_code=400, detail="Invalid ciphertext") from exc


@app.delete("/records/{record_id}")
def delete_record(record_id: str, session=Depends(require_role(["doctor", "archive_staff"])), request_id: str = Depends(get_request_id)):
    record = record_store.get_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    if session.role == "doctor" and record.created_by != session.username:
        raise HTTPException(status_code=403, detail="Insufficient role privileges")

    record_store.delete_record(record_id)
    audit_log.log_event(
        session.username,
        "delete_record",
        f"deleted record {record_id}",
        request_id=request_id,
    )
    return {"message": "Record deleted", "record_id": record_id}


@app.post("/records/encrypt")
def encrypt_record(request: EncryptRequest, session=Depends(require_role(["doctor", "archive_staff"])), request_id: str = Depends(get_request_id)):
    ciphertext = crypto.encrypt(request.plain_text)
    audit_log.log_event(
        session.username,
        "encrypt_record",
        f"record encrypted by {session.role}",
        request_id=request_id,
    )
    return {"ciphertext": ciphertext.hex()}


@app.post("/records/decrypt")
def decrypt_record(request: DecryptRequest, session=Depends(require_role(["doctor"])), request_id: str = Depends(get_request_id)):
    try:
        plaintext = crypto.decrypt(bytes.fromhex(request.ciphertext))
        audit_log.log_event(
            session.username,
            "decrypt_record",
            "record decrypted",
            request_id=request_id,
        )
        return {"plaintext": plaintext}
    except Exception as exc:
        audit_log.log_event(
            session.username,
            "decrypt_failed",
            "tampered ciphertext",
            request_id=request_id,
        )
        raise HTTPException(status_code=400, detail="Invalid ciphertext") from exc


@app.get("/audit/events")
def audit_events(
    session=Depends(require_role(["auditor"])),
    username: str | None = None,
    action: str | None = None,
    request_id: str | None = None,
):
    return audit_log.read_events(username=username, action=action, request_id=request_id)

<<<<<<< HEAD
# MedSecure

A simple secure medical record transfer demo with MFA and authenticated encryption.

## Features
- User authentication
- MFA via temporary OTP code
- Password hashing with bcrypt
- AES-GCM encrypted medical records
- Audit logging

## Run
Double-click `start_server.bat` or run:
```bat
cd /d d:\MedSecure
start_server.bat
```

The script will start the server and open the demo in your browser.

Then open:
- http://127.0.0.1:8001/

## Demo accounts
- doctor / doctor123
- archive / archive123
- auditor / auditor123

## Features
- MFA + session token + refresh token
- AES-GCM authenticated medical record encryption
- Role-based access control
- Record create/list/get/delete
- Audit log with filters: username, action, request_id
- SQLite persistence for users/sessions/records/audit

## Test
```bash
d:/MedSecure/.venv/Scripts/python.exe -m pytest -q app/tests
```
=======
# MedSecure_ATBM
>>>>>>> 0aedb4dcf2295378deab1f0f1789f1e44e088a92

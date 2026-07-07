from fastapi.testclient import TestClient
from app.main import app, session_store, user_store


client = TestClient(app)


def test_login_mfa_and_session_flow():
    response = client.post('/login', json={'username': 'doctor', 'password': 'doctor123'})
    assert response.status_code == 200
    assert response.json()['message'] == 'MFA required'

    code = response.json()['otp']
    response = client.post('/verify-mfa', json={'username': 'doctor', 'code': code})
    assert response.status_code == 200
    assert 'token' in response.json()
    token = response.json()['token']
    assert session_store.get_session(token) is not None

    auth = {'Authorization': f'Bearer {token}'}
    record_text = 'Patient: Nguyen Van A, diagnosis: influenza'
    response = client.post('/records/create', headers=auth, json={'owner': 'PatientA', 'plain_text': record_text})
    assert response.status_code == 200
    record_id = response.json()['record_id']

    response = client.get(f'/records/{record_id}', headers=auth)
    assert response.status_code == 200
    assert response.json()['plaintext'] == record_text

    response = client.delete(f'/records/{record_id}', headers=auth)
    assert response.status_code == 200

    response = client.get(f'/records/{record_id}', headers=auth)
    assert response.status_code == 404

    response = client.post('/logout', headers=auth)
    assert response.status_code == 200
    assert session_store.get_session(token) is None


def test_role_restrictions_for_decrypt():
    response = client.post('/login', json={'username': 'archive', 'password': 'archive123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'archive', 'code': code})
    assert response.status_code == 200
    token = response.json()['token']
    auth = {'Authorization': f'Bearer {token}'}

    response = client.post('/records/create', headers=auth, json={'owner': 'PatientB', 'plain_text': 'test'})
    assert response.status_code == 200

    response = client.get('/records/list', headers=auth)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

    response = client.post('/records/decrypt', headers=auth, json={'ciphertext': '00'})
    assert response.status_code == 403


def test_archive_staff_can_delete_doctor_record():
    response = client.post('/login', json={'username': 'doctor', 'password': 'doctor123'})
    assert response.status_code == 200
    code = response.json()['otp']
    response = client.post('/verify-mfa', json={'username': 'doctor', 'code': code})
    assert response.status_code == 200
    doctor_token = response.json()['token']
    doctor_auth = {'Authorization': f'Bearer {doctor_token}'}

    response = client.post('/records/create', headers=doctor_auth, json={'owner': 'PatientC', 'plain_text': 'doctor test'})
    assert response.status_code == 200
    record_id = response.json()['record_id']

    response = client.post('/login', json={'username': 'archive', 'password': 'archive123'})
    assert response.status_code == 200
    code = response.json()['otp']
    response = client.post('/verify-mfa', json={'username': 'archive', 'code': code})
    assert response.status_code == 200
    archive_token = response.json()['token']
    archive_auth = {'Authorization': f'Bearer {archive_token}'}

    response = client.delete(f'/records/{record_id}', headers=archive_auth)
    assert response.status_code == 200

    response = client.get(f'/records/{record_id}', headers=doctor_auth)
    assert response.status_code == 404


def test_refresh_session_rotates_token():
    response = client.post('/login', json={'username': 'doctor', 'password': 'doctor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'doctor', 'code': code})
    assert response.status_code == 200
    old_token = response.json()['token']
    auth = {'Authorization': f'Bearer {old_token}'}

    response = client.post('/refresh-session', headers=auth)
    assert response.status_code == 200
    new_token = response.json()['token']
    assert new_token != old_token
    assert session_store.get_session(old_token) is None
    assert session_store.get_session(new_token) is not None


def test_audit_access_for_auditor():
    response = client.post('/login', json={'username': 'auditor', 'password': 'auditor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'auditor', 'code': code})
    assert response.status_code == 200
    token = response.json()['token']
    auth = {'Authorization': f'Bearer {token}'}

    response = client.get('/audit/events', headers=auth)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_audit_filter_by_username_and_action():
    response = client.post('/login', json={'username': 'doctor', 'password': 'doctor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'doctor', 'code': code})
    assert response.status_code == 200
    doctor_token = response.json()['token']
    doctor_auth = {'Authorization': f'Bearer {doctor_token}'}

    response = client.post('/records/create', headers=doctor_auth, json={'owner': 'PatientD', 'plain_text': 'filter test'})
    assert response.status_code == 200

    response = client.post('/login', json={'username': 'auditor', 'password': 'auditor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'auditor', 'code': code})
    assert response.status_code == 200
    auditor_token = response.json()['token']
    auditor_auth = {'Authorization': f'Bearer {auditor_token}'}

    response = client.get('/audit/events?username=doctor&action=create_record', headers=auditor_auth)
    assert response.status_code == 200
    events = response.json()
    assert isinstance(events, list)
    assert any(event['action'] == 'create_record' and event['username'] == 'doctor' for event in events)


def test_audit_filter_by_request_id():
    response = client.post('/login', json={'username': 'doctor', 'password': 'doctor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'doctor', 'code': code})
    assert response.status_code == 200
    token = response.json()['token']
    auth = {'Authorization': f'Bearer {token}', 'X-Request-Id': 'reqid-test-123'}

    response = client.post('/records/create', headers=auth, json={'owner': 'PatientE', 'plain_text': 'request id test'})
    assert response.status_code == 200

    response = client.post('/login', json={'username': 'auditor', 'password': 'auditor123'})
    assert response.status_code == 200
    code = response.json()['otp']

    response = client.post('/verify-mfa', json={'username': 'auditor', 'code': code})
    assert response.status_code == 200
    auditor_token = response.json()['token']
    auditor_auth = {'Authorization': f'Bearer {auditor_token}'}

    response = client.get('/audit/events?request_id=reqid-test-123', headers=auditor_auth)
    assert response.status_code == 200
    events = response.json()
    assert isinstance(events, list)
    assert any(event['request_id'] == 'reqid-test-123' for event in events)

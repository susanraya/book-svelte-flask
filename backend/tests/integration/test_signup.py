"""Integration tests for POST /auth/signup (US-001).

Covers AC-001 (account creation, hashed password, session start), AC-002 (missing
field validation) and AC-003 (duplicate email rejection).
"""

import secrets

from sqlalchemy import inspect, text

from app import create_app
from app.database import SessionLocal

client = create_app().test_client()


def _find_credential_column(email: str) -> str | None:
    """Look (by reflection, never by reading app code) for the stored password value.

    Walks every table that has an `email` column and a column whose name suggests a
    password or hash, and returns the value stored for this email in the first such
    column found, or None if nothing matches.
    """
    session = SessionLocal()
    try:
        bind = session.get_bind()
        inspector = inspect(bind)
        for table_name in inspector.get_table_names():
            columns = [c["name"] for c in inspector.get_columns(table_name)]
            if "email" not in columns:
                continue
            candidate_columns = [c for c in columns if "pass" in c.lower() or "hash" in c.lower()]
            for candidate in candidate_columns:
                row = session.execute(
                    text(f"SELECT {candidate} FROM {table_name} WHERE email = :email"),
                    {"email": email},
                ).fetchone()
                if row is not None and row[0] is not None:
                    return str(row[0])
        return None
    finally:
        session.close()


def test_tc031_signup_with_new_email_creates_account_hashes_password_and_signs_in() -> None:
    email = "alice@example.com"
    pwd = secrets.token_urlsafe(16)

    response = client.post("/auth/signup", json={"email": email, "password": pwd})

    assert response.status_code == 201
    body = response.get_json()
    assert body["email"] == email
    assert "session_token" in body and body["session_token"]
    tok = body["session_token"]

    raw_text = response.get_data(as_text=True)
    assert pwd not in raw_text

    stored_value = _find_credential_column(email)
    assert stored_value is not None, (
        "could not find a stored credential record for alice@example.com"
    )
    assert stored_value != pwd

    logout_response = client.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"})
    assert logout_response.status_code == 200


def test_tc033_signup_rejected_when_email_is_missing() -> None:
    pwd = secrets.token_urlsafe(16)

    response = client.post("/auth/signup", json={"email": "", "password": pwd})

    assert response.status_code == 400
    body = response.get_json()
    assert body["message"].lower() == "email and password are required"

    stored_value = _find_credential_column("")
    assert stored_value is None


def test_tc034_signup_rejected_when_password_is_missing() -> None:
    email = "carol@example.com"

    response = client.post("/auth/signup", json={"email": email, "password": ""})

    assert response.status_code == 400
    body = response.get_json()
    assert body["message"].lower() == "email and password are required"

    stored_value = _find_credential_column(email)
    assert stored_value is None


def test_tc037_signup_rejected_for_an_already_registered_email() -> None:
    email = "dave@example.com"
    original_pwd = secrets.token_urlsafe(16)
    retry_pwd = secrets.token_urlsafe(16)

    first_response = client.post("/auth/signup", json={"email": email, "password": original_pwd})
    assert first_response.status_code == 201

    second_response = client.post("/auth/signup", json={"email": email, "password": retry_pwd})

    assert second_response.status_code == 409
    body = second_response.get_json()
    assert body["message"].lower() == "email already registered"

"""Integration tests for POST /auth/logout (US-003).

Covers AC-006 (logout ends the session and the former token is refused) and AC-007 /
NFR-003 (once signed out, or once a session has expired, protected endpoints such as
/shelves and /shelves/{shelf_id}/books refuse the token and return no protected content).
"""

import secrets
from datetime import datetime, timedelta

from sqlalchemy import inspect, text

from app import create_app
from app.database import SessionLocal

client = create_app().test_client()


def _shelf_id(body: object) -> str:
    """Pull the created shelf's id out of POST /shelves' body.

    The openapi document does not pin down the success shape for this stub endpoint,
    so this tries the field names a shelf id is plausibly returned under.
    """
    assert isinstance(body, dict)
    for key in ("id", "shelf_id", "shelfId"):
        if key in body:
            return str(body[key])
    raise AssertionError(f"could not find a shelf id in response body: {body!r}")


def _backdate_session(token: str) -> None:
    """Push the stored session's timestamps far into the past so it is now expired.

    Reflects the schema (never reads app code) to find whatever table holds this
    session token, and backdates every column that looks like it carries the
    session's creation time or expiry, whichever the app uses to judge expiry.
    """
    session = SessionLocal()
    try:
        bind = session.get_bind()
        inspector = inspect(bind)
        past = datetime.utcnow() - timedelta(days=3650)
        found = False
        for table_name in inspector.get_table_names():
            columns = [c["name"] for c in inspector.get_columns(table_name)]
            token_columns = [c for c in columns if "token" in c.lower()]
            time_columns = [
                c
                for c in columns
                if "expir" in c.lower() or "creat" in c.lower() or "issued" in c.lower()
            ]
            if not token_columns or not time_columns:
                continue
            for token_column in token_columns:
                match = session.execute(
                    text(f"SELECT 1 FROM {table_name} WHERE {token_column} = :token"),
                    {"token": token},
                ).fetchone()
                if match is None:
                    continue
                for time_column in time_columns:
                    session.execute(
                        text(
                            f"UPDATE {table_name} SET {time_column} = :past "
                            f"WHERE {token_column} = :token"
                        ),
                        {"past": past, "token": token},
                    )
                found = True
        session.commit()
        assert found, "could not locate the stored session for the issued token to backdate it"
    finally:
        session.close()


def test_tc009_logout_revokes_the_active_session_token() -> None:
    email = "dana@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    tok = signup_response.get_json()["session_token"]

    logout_response = client.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"})
    assert logout_response.status_code == 200
    logout_body = logout_response.get_json()
    assert logout_body["status"]

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})

    assert shelves_response.status_code == 401
    assert not isinstance(shelves_response.get_json(), list)


def test_tc011_protected_endpoints_refuse_access_after_logout() -> None:
    email = "frank@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    tok = signup_response.get_json()["session_token"]

    shelf_response = client.post(
        "/shelves",
        json={"name": "Sci-Fi"},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert shelf_response.status_code in (200, 201)
    shelf_id = _shelf_id(shelf_response.get_json())

    logout_response = client.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"})
    assert logout_response.status_code == 200

    books_response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"}
    )
    assert books_response.status_code == 401
    assert not isinstance(books_response.get_json(), list)

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})
    assert shelves_response.status_code == 401
    assert not isinstance(shelves_response.get_json(), list)


def test_tc013_a_protected_action_is_refused_once_the_session_token_has_expired() -> None:
    email = "harry@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    expired_token = signup_response.get_json()["session_token"]

    shelf_response = client.post(
        "/shelves",
        json={"name": "Travel"},
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert shelf_response.status_code in (200, 201)

    _backdate_session(expired_token)

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {expired_token}"})
    assert shelves_response.status_code == 401
    assert not isinstance(shelves_response.get_json(), list)

    new_shelf_response = client.post(
        "/shelves",
        json={"name": "Travel-2"},
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert new_shelf_response.status_code == 401

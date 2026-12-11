"""Unit tests for app.auth.service.logout and the shared session check."""

import secrets
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.auth.service import SESSION_TIMEOUT_MINUTES, AuthError, authenticate, logout, signup
from app.database import Base, SessionLocal, engine
from app.errors import UNAUTHORIZED
from app.models import Session

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def test_ac006_logout_revokes_the_session_so_it_no_longer_authenticates():
    pw = secrets.token_urlsafe(16)
    result = signup("eve@example.com", pw)

    logout(result.session_token)

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == result.session_token))
        assert session is not None
        assert session.revoked_at is not None

    with pytest.raises(AuthError) as exc_info:
        authenticate(result.session_token)
    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac006_logout_rejects_a_missing_token():
    with pytest.raises(AuthError) as exc_info:
        logout(None)

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac006_logout_rejects_an_unknown_token():
    with pytest.raises(AuthError) as exc_info:
        logout(secrets.token_urlsafe(32))

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac006_logout_rejects_an_already_revoked_token():
    pw = secrets.token_urlsafe(16)
    result = signup("frank2@example.com", pw)
    logout(result.session_token)

    with pytest.raises(AuthError) as exc_info:
        logout(result.session_token)

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac007_authenticate_rejects_a_missing_token():
    with pytest.raises(AuthError) as exc_info:
        authenticate(None)

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac007_authenticate_rejects_an_unknown_token():
    with pytest.raises(AuthError) as exc_info:
        authenticate(secrets.token_urlsafe(32))

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac007_authenticate_returns_the_user_for_a_live_session():
    pw = secrets.token_urlsafe(16)
    result = signup("grace@example.com", pw)

    user = authenticate(result.session_token)

    assert user.id == result.user_id
    assert user.email == "grace@example.com"


def test_ac007_authenticate_rejects_an_expired_session():
    pw = secrets.token_urlsafe(16)
    result = signup("harriet@example.com", pw)

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == result.session_token))
        assert session is not None
        session.created_at = datetime.now(UTC) - timedelta(minutes=SESSION_TIMEOUT_MINUTES + 1)
        db.commit()

    with pytest.raises(AuthError) as exc_info:
        authenticate(result.session_token)

    assert exc_info.value.error_code == UNAUTHORIZED


def test_ac007_logout_rejects_an_expired_session():
    pw = secrets.token_urlsafe(16)
    result = signup("ivan@example.com", pw)

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == result.session_token))
        assert session is not None
        session.created_at = datetime.now(UTC) - timedelta(minutes=SESSION_TIMEOUT_MINUTES + 1)
        db.commit()

    with pytest.raises(AuthError) as exc_info:
        logout(result.session_token)

    assert exc_info.value.error_code == UNAUTHORIZED

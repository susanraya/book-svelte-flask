"""Unit tests for app.auth.service.login."""

import secrets

import pytest
from sqlalchemy import select

from app.auth.service import AuthError, login, signup
from app.database import Base, SessionLocal, engine
from app.errors import INVALID_CREDENTIALS
from app.models import Session

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def test_ac004_signs_in_with_correct_credentials_and_starts_a_session():
    pw = secrets.token_urlsafe(16)
    signup("alice@example.com", pw)

    result = login("alice@example.com", pw)

    assert result.email == "alice@example.com"
    assert result.session_token

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == result.session_token))
        assert session is not None
        assert session.user_id == result.user_id
        assert session.revoked_at is None


def test_ac005_rejects_a_wrong_password_with_the_generic_message():
    pw = secrets.token_urlsafe(16)
    wrong_pw = secrets.token_urlsafe(16)
    signup("bob@example.com", pw)

    with pytest.raises(AuthError) as exc_info:
        login("bob@example.com", wrong_pw)

    assert exc_info.value.error_code == INVALID_CREDENTIALS


def test_ac005_rejects_an_unregistered_email_with_the_same_generic_message():
    with pytest.raises(AuthError) as exc_info:
        login("unknown@example.com", secrets.token_urlsafe(16))

    assert exc_info.value.error_code == INVALID_CREDENTIALS


def test_ac005_rejects_a_missing_email():
    with pytest.raises(AuthError) as exc_info:
        login("", secrets.token_urlsafe(16))

    assert exc_info.value.error_code == INVALID_CREDENTIALS


def test_ac005_rejects_a_missing_password():
    pw = secrets.token_urlsafe(16)
    signup("carol@example.com", pw)

    with pytest.raises(AuthError) as exc_info:
        login("carol@example.com", "")

    assert exc_info.value.error_code == INVALID_CREDENTIALS


def test_ac005_same_error_for_wrong_password_and_unknown_email():
    pw = secrets.token_urlsafe(16)
    wrong_pw = secrets.token_urlsafe(16)
    signup("dave@example.com", pw)

    with pytest.raises(AuthError) as wrong_password_exc:
        login("dave@example.com", wrong_pw)

    with pytest.raises(AuthError) as unknown_email_exc:
        login("unknown2@example.com", secrets.token_urlsafe(16))

    assert wrong_password_exc.value.error_code == unknown_email_exc.value.error_code

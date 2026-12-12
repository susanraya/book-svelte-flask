"""Unit tests for app.auth.service.signup."""

import secrets

import pytest
from sqlalchemy import select

from app.auth.service import AuthError, signup
from app.database import Base, SessionLocal, engine
from app.errors import EMAIL_ALREADY_REGISTERED, EMAIL_AND_PASSWORD_REQUIRED
from app.models import Session, User

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def test_ac001_creates_account_hashes_credential_and_returns_a_live_session():
    pw = secrets.token_urlsafe(16)

    result = signup("alice@example.com", pw)

    assert result.email == "alice@example.com"
    assert result.user_id
    assert result.session_token

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == "alice@example.com"))
        assert user is not None
        assert user.password_hash != pw
        assert pw not in user.password_hash

        session = db.scalar(select(Session).where(Session.token == result.session_token))
        assert session is not None
        assert session.user_id == user.id
        assert session.revoked_at is None


def test_ac002_rejects_a_missing_email():
    pw = secrets.token_urlsafe(16)

    with pytest.raises(AuthError) as exc_info:
        signup("", pw)

    assert exc_info.value.error_code == EMAIL_AND_PASSWORD_REQUIRED


def test_ac002_rejects_a_missing_credential():
    with pytest.raises(AuthError) as exc_info:
        signup("carol@example.com", "")

    assert exc_info.value.error_code == EMAIL_AND_PASSWORD_REQUIRED


def test_ac003_rejects_an_already_registered_email():
    first_pw = secrets.token_urlsafe(16)
    second_pw = secrets.token_urlsafe(16)
    signup("dave@example.com", first_pw)

    with pytest.raises(AuthError) as exc_info:
        signup("dave@example.com", second_pw)

    assert exc_info.value.error_code == EMAIL_ALREADY_REGISTERED

    with SessionLocal() as db:
        users = db.scalars(select(User).where(User.email == "dave@example.com")).all()
        assert len(users) == 1

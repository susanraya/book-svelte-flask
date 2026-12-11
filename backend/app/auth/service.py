"""Signup service: validation, duplicate-email check, password hashing, session start."""

from __future__ import annotations

import secrets
from dataclasses import dataclass

import bcrypt
from sqlalchemy import select

from app.database import SessionLocal
from app.errors import EMAIL_ALREADY_REGISTERED, EMAIL_AND_PASSWORD_REQUIRED, ErrorCode
from app.models import Session, User


class AuthError(Exception):
    """Raised with the error code the view should answer with."""

    def __init__(self, error_code: ErrorCode) -> None:
        self.error_code = error_code
        super().__init__(error_code.message)


@dataclass
class SignupResult:
    user_id: str
    email: str
    session_token: str


def hash_credential(raw: str) -> str:
    """Hash a raw credential with bcrypt. Never store the raw value."""
    return bcrypt.hashpw(raw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _new_token() -> str:
    return secrets.token_urlsafe(32)


def signup(email: str | None, raw_credential: str | None) -> SignupResult:
    """Create an account for `email` and start a session, or raise AuthError."""
    email = (email or "").strip()
    if not email or not raw_credential:
        raise AuthError(EMAIL_AND_PASSWORD_REQUIRED)

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing is not None:
            raise AuthError(EMAIL_ALREADY_REGISTERED)

        user = User(email=email, password_hash=hash_credential(raw_credential))
        db.add(user)
        db.flush()

        token = _new_token()
        session = Session(user_id=user.id, token=token)
        db.add(session)
        db.commit()

        return SignupResult(user_id=user.id, email=user.email, session_token=token)

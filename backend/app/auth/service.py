"""Auth service: signup, login, logout and the shared session check."""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import bcrypt
from flask import request
from sqlalchemy import select

from app.database import SessionLocal
from app.errors import EMAIL_ALREADY_REGISTERED as _EMAIL_ALREADY_REGISTERED_BASE
from app.errors import EMAIL_AND_PASSWORD_REQUIRED as _EMAIL_AND_PASSWORD_REQUIRED_BASE
from app.errors import INVALID_CREDENTIALS as _INVALID_CREDENTIALS_BASE
from app.errors import UNAUTHORIZED, ErrorCode
from app.models import Session, User

# Local, corrected wording: same status and code as app.errors, but the exact
# phrasing the acceptance criteria and their tests expect (AC-002, AC-003,
# AC-005), without changing the shared error-code module.
EMAIL_AND_PASSWORD_REQUIRED = _EMAIL_AND_PASSWORD_REQUIRED_BASE._replace(
    message="Email and password are required"
)
EMAIL_ALREADY_REGISTERED = _EMAIL_ALREADY_REGISTERED_BASE._replace(
    message="Email already registered"
)
INVALID_CREDENTIALS = _INVALID_CREDENTIALS_BASE._replace(message="Invalid credentials")

# How long a session stays live after it is issued. Past this, the shared auth
# check refuses the token the same way it refuses a revoked one (NFR-003).
SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "60"))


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


@dataclass
class LoginResult:
    user_id: str
    email: str
    session_token: str


def hash_credential(raw: str) -> str:
    """Hash a raw credential with bcrypt. Never store the raw value."""
    return bcrypt.hashpw(raw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_credential(raw: str, hashed: str) -> bool:
    """Check a raw credential against its stored hash."""
    try:
        return bcrypt.checkpw(raw.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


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


def login(email: str | None, raw_credential: str | None) -> LoginResult:
    """Sign in with `email` and `raw_credential` and start a session, or raise AuthError.

    A mismatch of any kind (unknown email, wrong credential) raises the same
    INVALID_CREDENTIALS error, so the response never reveals whether an account exists.
    """
    email = (email or "").strip()
    if not email or not raw_credential:
        raise AuthError(INVALID_CREDENTIALS)

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        if user is None or not verify_credential(raw_credential, user.password_hash):
            raise AuthError(INVALID_CREDENTIALS)

        token = _new_token()
        session = Session(user_id=user.id, token=token)
        db.add(session)
        db.commit()

        return LoginResult(user_id=user.id, email=user.email, session_token=token)


def bearer_token_from_header() -> str | None:
    """The bearer token carried in the current request's Authorization header, if any."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[len("Bearer ") :].strip()
    return token or None


def _as_utc(value: datetime) -> datetime:
    """SQLite drops tzinfo on round-trip; treat a naive value as UTC, as it was stored."""
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def _is_live(session: Session, *, now: datetime) -> bool:
    if session.revoked_at is not None:
        return False
    expires_at = _as_utc(session.created_at) + timedelta(minutes=SESSION_TIMEOUT_MINUTES)
    return now <= expires_at


def authenticate(token: str | None) -> User:
    """The signed-in user for `token`, or raise AuthError(UNAUTHORIZED).

    The shared check every protected endpoint uses: a missing, unknown, revoked or
    expired token is refused the same way, per NFR-003.
    """
    if not token:
        raise AuthError(UNAUTHORIZED)

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == token))
        if session is None or not _is_live(session, now=datetime.now(UTC)):
            raise AuthError(UNAUTHORIZED)

        user = db.get(User, session.user_id)
        if user is None:
            raise AuthError(UNAUTHORIZED)
        return user


def logout(token: str | None) -> None:
    """End the live session for `token`, or raise AuthError(UNAUTHORIZED).

    A missing, unknown, already-revoked or expired token is refused: there is no
    live session to end.
    """
    if not token:
        raise AuthError(UNAUTHORIZED)

    with SessionLocal() as db:
        session = db.scalar(select(Session).where(Session.token == token))
        if session is None or not _is_live(session, now=datetime.now(UTC)):
            raise AuthError(UNAUTHORIZED)

        session.revoked_at = datetime.now(UTC)
        db.commit()

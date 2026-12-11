"""Error codes the API returns.

One constant per error, each carrying the HTTP status it answers with and a short
message for the `message` field of `app.schemas.ErrorOut`.
"""

from typing import NamedTuple


class ErrorCode(NamedTuple):
    status: int
    code: str
    message: str


EMAIL_AND_PASSWORD_REQUIRED = ErrorCode(
    status=400,
    code="email_and_password_required",
    message="Email and password are required.",
)

EMAIL_ALREADY_REGISTERED = ErrorCode(
    status=409,
    code="email_already_registered",
    message="That email is already registered.",
)

INVALID_CREDENTIALS = ErrorCode(
    status=401,
    code="invalid_credentials",
    message="Invalid credentials.",
)

UNAUTHORIZED = ErrorCode(
    status=401,
    code="unauthorized",
    message="A valid session is required.",
)

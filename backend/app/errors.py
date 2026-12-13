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

SHELF_NOT_FOUND = ErrorCode(
    status=404,
    code="shelf_not_found",
    message="Shelf not found.",
)

BOOK_NOT_FOUND = ErrorCode(
    status=404,
    code="book_not_found",
    message="Book not found.",
)

INVALID_SHELF_NAME = ErrorCode(
    status=400,
    code="invalid_shelf_name",
    message="Shelf name must be between 1 and 100 characters.",
)

SHELF_NAME_TAKEN = ErrorCode(
    status=409,
    code="shelf_name_taken",
    message="That shelf name is already taken.",
)

TITLE_AND_AUTHOR_REQUIRED = ErrorCode(
    status=400,
    code="title_and_author_required",
    message="Title and author are required.",
)

SHELF_FULL = ErrorCode(
    status=409,
    code="shelf_full",
    message="This shelf is full.",
)

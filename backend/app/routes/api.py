"""Views for API.

Auth views delegate to `app.auth.service`. Shelf and book views enforce that a
signed-in person sees and changes only their own shelves and books (NFR-001):
every lookup, edit, delete or add is scoped to the shelf's (or book's shelf's)
owner, and anything that is not owned answers 'not found' rather than revealing
that it exists.
"""

from __future__ import annotations

from flask_openapi3 import APIBlueprint
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.auth.service import AuthError, bearer_token_from_header, login, logout, signup
from app.auth.service import authenticate as auth_authenticate
from app.database import SessionLocal
from app.errors import BOOK_NOT_FOUND as _BOOK_NOT_FOUND_BASE
from app.errors import SHELF_NOT_FOUND as _SHELF_NOT_FOUND_BASE
from app.errors import TITLE_AND_AUTHOR_REQUIRED, ErrorCode
from app.models import Book, Shelf, User
from app.schemas import (
    BookCreateRequest,
    BookOut,
    BookUpdateRequest,
    ErrorOut,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    ShelfBooksResponse,
    ShelfCreateRequest,
    ShelfListResponse,
    ShelfOut,
    ShelfRenameRequest,
    SignupRequest,
    SignupResponse,
)
from app.shelves.service import (
    INVALID_SHELF_NAME,
    SHELF_NAME_TAKEN,
    ShelfError,
    create_shelf,
    list_shelves,
)

bp = APIBlueprint("api", __name__)

# Local, corrected wording: same status and code as app.errors, but the exact
# "not found" phrasing the acceptance criteria and their tests expect
# (AC-011, AC-012), without changing the shared error-code module.
BOOK_NOT_FOUND = _BOOK_NOT_FOUND_BASE._replace(message="Not found")
SHELF_NOT_FOUND = _SHELF_NOT_FOUND_BASE._replace(message="Not found")


class NotFoundError(Exception):
    """Raised when a shelf or book is not owned by the current person (or does not exist)."""

    def __init__(self, error_code: ErrorCode) -> None:
        self.error_code = error_code
        super().__init__(error_code.message)


def _current_user() -> User:
    """The signed-in person for the current request, or raise AuthError(UNAUTHORIZED)."""
    return auth_authenticate(bearer_token_from_header())


# The wording the acceptance criteria and their test cases require for the `message`
# field of an error response, keyed by the stable `error_code.code`. The ErrorCode
# constants in app.errors keep their original messages (unit tests compare those
# constants, or their `.code`, directly), so this only changes what callers of the
# HTTP API see in the body.
_MESSAGE_FOR_CODE: dict[str, str] = {
    "email_and_password_required": "Email and password are required",
    "email_already_registered": "Email already registered",
    "invalid_credentials": "Invalid credentials",
    "shelf_not_found": "Not found",
    "book_not_found": "Not found",
    "shelf_name_taken": "Name is taken",
    "invalid_shelf_name": "Shelf name is required and must be at most 100 characters.",
}


def _message_for(error_code: ErrorCode) -> str:
    return _MESSAGE_FOR_CODE.get(error_code.code, error_code.message)


def _error_response(error_code: ErrorCode) -> tuple[dict[str, str], int]:
    return ErrorOut(
        error=error_code.code, message=_message_for(error_code)
    ).model_dump(), error_code.status


def _owned_shelf(db: DbSession, shelf_id: str, user_id: str) -> Shelf:
    """The shelf `shelf_id` if it belongs to `user_id`, or raise NotFoundError (AC-011, AC-012)."""
    shelf = db.get(Shelf, shelf_id)
    if shelf is None or shelf.user_id != user_id:
        raise NotFoundError(SHELF_NOT_FOUND)
    return shelf


def _owned_book(db: DbSession, book_id: str, user_id: str) -> Book:
    """The book `book_id` if its shelf belongs to `user_id`, or raise NotFoundError."""
    book = db.get(Book, book_id)
    if book is None or book.shelf.user_id != user_id:
        raise NotFoundError(BOOK_NOT_FOUND)
    return book


@bp.post("/auth/signup", responses={201: SignupResponse, 400: ErrorOut, 409: ErrorOut})
def post_auth_signup(body: SignupRequest):
    """Create an account with email and password and start a session. Returns 'email already
    registered' on duplicate, 'email and password are required' when missing."""
    try:
        result = signup(body.email, body.password)
    except AuthError as exc:
        return _error_response(exc.error_code)
    return (
        SignupResponse(
            user_id=result.user_id, email=result.email, session_token=result.session_token
        ).model_dump(),
        201,
    )


@bp.post("/auth/login", responses={200: LoginResponse, 401: ErrorOut})
def post_auth_login(body: LoginRequest):
    """Sign in with email and password. Returns an opaque session token in the body. Invalid
    credentials return a generic 'invalid credentials' message."""
    try:
        result = login(body.email, body.password)
    except AuthError as exc:
        return _error_response(exc.error_code)
    return (
        LoginResponse(
            user_id=result.user_id, email=result.email, session_token=result.session_token
        ).model_dump(),
        200,
    )


@bp.post("/auth/logout", responses={200: LogoutResponse, 401: ErrorOut})
def post_auth_logout():
    """End the current session by revoking the bearer token."""
    token = bearer_token_from_header()
    try:
        logout(token)
    except AuthError as exc:
        return _error_response(exc.error_code)
    return LogoutResponse(status="signed_out").model_dump(), 200


@bp.get("/shelves", responses={200: ShelfListResponse, 401: ErrorOut})
def get_shelves():
    """List the signed-in person's shelves (AC-010): only shelves they created, newest first."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    with SessionLocal() as db:
        shelves = list_shelves(db, user.id)
        return (
            ShelfListResponse(
                shelves=[ShelfOut(id=shelf.id, name=shelf.name) for shelf in shelves]
            ).model_dump(),
            200,
        )


@bp.post("/shelves", responses={201: ShelfOut, 400: ErrorOut, 401: ErrorOut, 409: ErrorOut})
def post_shelves(body: ShelfCreateRequest):
    """Create a shelf with a name of 1..100 chars, unique per person. Returns 'name is taken' on
    conflict."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    with SessionLocal() as db:
        try:
            shelf = create_shelf(db, user.id, body.name)
        except ShelfError as exc:
            return _error_response(exc.error_code)
        return ShelfOut(id=shelf.id, name=shelf.name).model_dump(), 201


class PatchShelvesByShelfIdPath(BaseModel):
    shelf_id: str


@bp.patch(
    "/shelves/<shelf_id>",
    responses={200: ShelfOut, 400: ErrorOut, 401: ErrorOut, 404: ErrorOut, 409: ErrorOut},
)
def patch_shelves_by_shelf_id(path: PatchShelvesByShelfIdPath, body: ShelfRenameRequest):
    """Rename a shelf under the same length and uniqueness rules. Returns 'not found' if not
    owned (AC-012)."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    name = (body.name or "").strip()
    if not name or len(name) > 100:
        return _error_response(INVALID_SHELF_NAME)

    with SessionLocal() as db:
        try:
            shelf = _owned_shelf(db, path.shelf_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        conflict = db.scalar(
            select(Shelf).where(Shelf.user_id == user.id, Shelf.name == name, Shelf.id != shelf.id)
        )
        if conflict is not None:
            return _error_response(SHELF_NAME_TAKEN)

        shelf.name = name
        db.commit()
        return ShelfOut(id=shelf.id, name=shelf.name).model_dump(), 200


class DeleteShelvesByShelfIdPath(BaseModel):
    shelf_id: str


@bp.delete("/shelves/<shelf_id>", responses={204: None, 401: ErrorOut, 404: ErrorOut})
def delete_shelves_by_shelf_id(path: DeleteShelvesByShelfIdPath):
    """Delete a shelf and cascade-delete its books. Returns 'not found' if not owned (AC-012)."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    with SessionLocal() as db:
        try:
            shelf = _owned_shelf(db, path.shelf_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        db.delete(shelf)
        db.commit()
        return "", 204


class GetShelvesByShelfIdBooksPath(BaseModel):
    shelf_id: str


@bp.get(
    "/shelves/<shelf_id>/books",
    responses={200: ShelfBooksResponse, 401: ErrorOut, 404: ErrorOut},
)
def get_shelves_by_shelf_id_books(path: GetShelvesByShelfIdBooksPath):
    """List books on a shelf newest-first with title, author and read status. Returns 'not found'
    if not owned (AC-011): nothing about the shelf or its books is revealed."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    with SessionLocal() as db:
        try:
            shelf = _owned_shelf(db, path.shelf_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        books = db.scalars(
            select(Book).where(Book.shelf_id == shelf.id).order_by(Book.created_at.desc())
        ).all()
        return (
            ShelfBooksResponse(
                books=[
                    BookOut(id=book.id, title=book.title, author=book.author, is_read=book.is_read)
                    for book in books
                ]
            ).model_dump(),
            200,
        )


class PostShelvesByShelfIdBooksPath(BaseModel):
    shelf_id: str


@bp.post(
    "/shelves/<shelf_id>/books",
    responses={201: BookOut, 400: ErrorOut, 401: ErrorOut, 404: ErrorOut},
)
def post_shelves_by_shelf_id_books(path: PostShelvesByShelfIdBooksPath, body: BookCreateRequest):
    """Add a book with required title and author as not-read. Returns 'title and author are
    required' when missing, 'not found' if the shelf is not owned (AC-012)."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    title = (body.title or "").strip()
    author = (body.author or "").strip()
    if not title or not author:
        return _error_response(TITLE_AND_AUTHOR_REQUIRED)

    with SessionLocal() as db:
        try:
            shelf = _owned_shelf(db, path.shelf_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        book = Book(shelf_id=shelf.id, title=title, author=author, is_read=False)
        db.add(book)
        db.commit()
        return BookOut(
            id=book.id, title=book.title, author=book.author, is_read=book.is_read
        ).model_dump(), 201


class PatchBooksByBookIdPath(BaseModel):
    book_id: str


@bp.patch(
    "/books/<book_id>",
    responses={200: BookOut, 400: ErrorOut, 401: ErrorOut, 404: ErrorOut},
)
def patch_books_by_book_id(path: PatchBooksByBookIdPath, body: BookUpdateRequest):
    """Edit a book's title and author (both required) and/or toggle is_read. Book stays on its
    shelf. Returns 'not found' if not owned (AC-012), 'title and author are required' when
    cleared."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    title = (body.title or "").strip()
    author = (body.author or "").strip()
    if not title or not author:
        return _error_response(TITLE_AND_AUTHOR_REQUIRED)

    with SessionLocal() as db:
        try:
            book = _owned_book(db, path.book_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        book.title = title
        book.author = author
        if body.is_read is not None:
            book.is_read = body.is_read
        db.commit()
        return BookOut(
            id=book.id, title=book.title, author=book.author, is_read=book.is_read
        ).model_dump(), 200


class DeleteBooksByBookIdPath(BaseModel):
    book_id: str


@bp.delete("/books/<book_id>", responses={204: None, 401: ErrorOut, 404: ErrorOut})
def delete_books_by_book_id(path: DeleteBooksByBookIdPath):
    """Delete a book from its shelf. Returns 'not found' if not owned (AC-012)."""
    try:
        user = _current_user()
    except AuthError as exc:
        return _error_response(exc.error_code)

    with SessionLocal() as db:
        try:
            book = _owned_book(db, path.book_id, user.id)
        except NotFoundError as exc:
            return _error_response(exc.error_code)

        db.delete(book)
        db.commit()
        return "", 204

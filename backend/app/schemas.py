"""Pydantic request/response models for the API.

Field names are the JSON field names the generated client and its tests use, so
name each field for what it holds. One shared model describes every error body.
"""

from pydantic import BaseModel


class ErrorOut(BaseModel):
    """The body of every error response, whatever the endpoint."""

    error: str
    message: str


class SignupRequest(BaseModel):
    """Body of POST /auth/signup."""

    email: str
    password: str


class SignupResponse(BaseModel):
    """Body returned by POST /auth/signup: the created account and a live session."""

    user_id: str
    email: str
    session_token: str


class LoginRequest(BaseModel):
    """Body of POST /auth/login."""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Body returned by POST /auth/login: an opaque session token for the signed-in person."""

    user_id: str
    email: str
    session_token: str


class LogoutResponse(BaseModel):
    """Body returned by POST /auth/logout: confirms the session has been ended."""

    status: str


class ShelfOut(BaseModel):
    """A single shelf owned by the signed-in person."""

    id: str
    name: str


class ShelfListResponse(BaseModel):
    """Body returned by GET /shelves: only the signed-in person's own shelves."""

    shelves: list[ShelfOut]


class ShelfCreateRequest(BaseModel):
    """Body of POST /shelves."""

    name: str


class ShelfRenameRequest(BaseModel):
    """Body of PATCH /shelves/{shelf_id}."""

    name: str


class BookOut(BaseModel):
    """A single book on a shelf, as shown in a shelf's book list."""

    id: str
    title: str
    author: str
    is_read: bool


class ShelfBooksResponse(BaseModel):
    """Body returned by GET /shelves/{shelf_id}/books: the shelf's books, newest first."""

    books: list[BookOut]


class BookCreateRequest(BaseModel):
    """Body of POST /shelves/{shelf_id}/books."""

    title: str
    author: str


class BookUpdateRequest(BaseModel):
    """Body of PATCH /books/{book_id}: title and author are required; is_read toggles."""

    title: str
    author: str
    is_read: bool | None = None

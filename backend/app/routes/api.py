"""Views for API.

Endpoints the approved API spec declares without naming a component that owns them.

Every view is a stub returning a placeholder. The shape comes from the approved
API spec; the behaviour does not exist yet.
"""

from flask_openapi3 import APIBlueprint
from pydantic import BaseModel

from app.auth.service import AuthError, bearer_token_from_header, login, logout, signup
from app.schemas import (
    ErrorOut,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    SignupRequest,
    SignupResponse,
)
from app.stubs import not_implemented

bp = APIBlueprint("api", __name__)


@bp.post("/auth/signup", responses={201: SignupResponse, 400: ErrorOut, 409: ErrorOut})
def post_auth_signup(body: SignupRequest):
    """Create an account with email and password and start a session. Returns 'email already
    registered' on duplicate, 'email and password are required' when missing."""
    try:
        result = signup(body.email, body.password)
    except AuthError as exc:
        err = exc.error_code
        return ErrorOut(error=err.code, message=err.message).model_dump(), err.status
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
        err = exc.error_code
        return ErrorOut(error=err.code, message=err.message).model_dump(), err.status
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
        err = exc.error_code
        return ErrorOut(error=err.code, message=err.message).model_dump(), err.status
    return LogoutResponse(status="signed_out").model_dump(), 200


@bp.get("/shelves")
def get_shelves() -> dict[str, str]:
    """List the signed-in person's shelves."""
    return not_implemented("GET /shelves")


@bp.post("/shelves")
def post_shelves() -> dict[str, str]:
    """Create a shelf with a name of 1..100 chars, unique per person. Returns 'name is taken' on
    conflict."""
    return not_implemented("POST /shelves")


class PatchShelvesByShelfIdPath(BaseModel):
    shelf_id: str


@bp.patch("/shelves/<shelf_id>")
def patch_shelves_by_shelf_id(path: PatchShelvesByShelfIdPath) -> dict[str, str]:
    """Rename a shelf under the same length and uniqueness rules. Returns 'not found' if not
    owned."""
    return not_implemented("PATCH /shelves/{shelf_id}")


class DeleteShelvesByShelfIdPath(BaseModel):
    shelf_id: str


@bp.delete("/shelves/<shelf_id>")
def delete_shelves_by_shelf_id(path: DeleteShelvesByShelfIdPath) -> dict[str, str]:
    """Delete a shelf and cascade-delete its books. Returns 'not found' if not owned."""
    return not_implemented("DELETE /shelves/{shelf_id}")


class GetShelvesByShelfIdBooksPath(BaseModel):
    shelf_id: str


@bp.get("/shelves/<shelf_id>/books")
def get_shelves_by_shelf_id_books(path: GetShelvesByShelfIdBooksPath) -> dict[str, str]:
    """List books on a shelf newest-first with title, author and read status. Returns 'not found'
    if not owned."""
    return not_implemented("GET /shelves/{shelf_id}/books")


class PostShelvesByShelfIdBooksPath(BaseModel):
    shelf_id: str


@bp.post("/shelves/<shelf_id>/books")
def post_shelves_by_shelf_id_books(path: PostShelvesByShelfIdBooksPath) -> dict[str, str]:
    """Add a book with required title and author as not-read. Returns 'shelf full' when at
    MAX_BOOKS_PER_SHELF, 'title and author are required' when missing, 'not found' if not owned."""
    return not_implemented("POST /shelves/{shelf_id}/books")


class PatchBooksByBookIdPath(BaseModel):
    book_id: str


@bp.patch("/books/<book_id>")
def patch_books_by_book_id(path: PatchBooksByBookIdPath) -> dict[str, str]:
    """Edit a book's title and author (both required) and/or toggle is_read. Book stays on its
    shelf. Returns 'not found' if not owned, 'title and author are required' when cleared."""
    return not_implemented("PATCH /books/{book_id}")


class DeleteBooksByBookIdPath(BaseModel):
    book_id: str


@bp.delete("/books/<book_id>")
def delete_books_by_book_id(path: DeleteBooksByBookIdPath) -> dict[str, str]:
    """Delete a book from its shelf. Returns 'not found' if not owned."""
    return not_implemented("DELETE /books/{book_id}")

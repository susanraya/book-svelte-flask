"""Book service: edit a book's title/author and toggle its read status.

Owns the logic behind PATCH /books/{book_id} (AC-026, AC-027). Ownership itself
is checked by the caller (the view, via `_owned_book`): the functions here only
operate on a `Book` already known to belong to the signed-in person.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session as DbSession

from app.errors import TITLE_AND_AUTHOR_REQUIRED, ErrorCode
from app.models import Book


class BookError(Exception):
    """Raised with the error code the view should answer with."""

    def __init__(self, error_code: ErrorCode) -> None:
        self.error_code = error_code
        super().__init__(error_code.message)


@dataclass
class BookResult:
    id: str
    title: str
    author: str
    is_read: bool


def update_book(
    db: DbSession,
    book: Book,
    raw_title: str | None,
    raw_author: str | None,
    is_read: bool | None,
) -> BookResult:
    """Update `book`'s title and author, and optionally its read status.

    `book` must already be known to belong to the caller: this does not check
    ownership. Both a title and an author are required, once trimmed, or
    BookError(TITLE_AND_AUTHOR_REQUIRED) is raised. When `is_read` is given, it
    replaces the book's read status outright (AC-026, AC-027); when it is None,
    the current read status is left unchanged.
    """
    title = (raw_title or "").strip()
    author = (raw_author or "").strip()
    if not title or not author:
        raise BookError(TITLE_AND_AUTHOR_REQUIRED)

    book.title = title
    book.author = author
    if is_read is not None:
        book.is_read = is_read
    db.commit()
    return BookResult(id=book.id, title=book.title, author=book.author, is_read=book.is_read)


def toggle_read(db: DbSession, book: Book) -> BookResult:
    """Flip `book`'s read status and return the updated book (AC-026, AC-027).

    `book` must already be known to belong to the caller: this does not check
    ownership.
    """
    book.is_read = not book.is_read
    db.commit()
    return BookResult(id=book.id, title=book.title, author=book.author, is_read=book.is_read)

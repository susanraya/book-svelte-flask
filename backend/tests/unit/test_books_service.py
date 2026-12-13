"""Unit tests for the book toggle service (AC-026, AC-027)."""

import secrets

from app.auth.service import signup
from app.books.service import toggle_read, update_book
from app.database import Base, SessionLocal, engine
from app.models import Book, Shelf

Base.metadata.create_all(bind=engine)


def _book(db, title: str = "Dune", author: str = "Frank Herbert", is_read: bool = False) -> Book:
    pw = secrets.token_urlsafe(16)
    user_id = signup("book-service-" + secrets.token_hex(4) + "@example.com", pw).user_id
    shelf = Shelf(user_id=user_id, name="To Read")
    db.add(shelf)
    db.commit()
    book = Book(shelf_id=shelf.id, title=title, author=author, is_read=is_read)
    db.add(book)
    db.commit()
    return book


def test_ac026_toggles_a_not_read_book_to_read():
    with SessionLocal() as db:
        book = _book(db, is_read=False)

        result = toggle_read(db, book)

        assert result.is_read is True
        assert book.is_read is True


def test_ac027_toggles_a_read_book_to_not_read():
    with SessionLocal() as db:
        book = _book(db, is_read=True)

        result = toggle_read(db, book)

        assert result.is_read is False
        assert book.is_read is False


def test_ac026_update_book_sets_is_read_true_when_given():
    with SessionLocal() as db:
        book = _book(db, is_read=False)

        result = update_book(db, book, "Dune", "Frank Herbert", True)

        assert result.is_read is True
        assert result.title == "Dune"
        assert result.author == "Frank Herbert"


def test_ac027_update_book_sets_is_read_false_when_given():
    with SessionLocal() as db:
        book = _book(db, is_read=True)

        result = update_book(db, book, "Sapiens", "Yuval Noah Harari", False)

        assert result.is_read is False
        assert result.title == "Sapiens"
        assert result.author == "Yuval Noah Harari"


def test_update_book_leaves_read_status_unchanged_when_is_read_is_none():
    with SessionLocal() as db:
        book = _book(db, is_read=True)

        result = update_book(db, book, "Sapiens", "Yuval Noah Harari", None)

        assert result.is_read is True

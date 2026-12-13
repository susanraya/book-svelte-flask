"""Unit tests for editing a book's title and author (AC-028, AC-029)."""

import secrets

from app.auth.service import signup
from app.books.service import BookError, update_book
from app.database import Base, SessionLocal, engine
from app.errors import TITLE_AND_AUTHOR_REQUIRED
from app.models import Book, Shelf

Base.metadata.create_all(bind=engine)


def _book(db, title: str = "The Hobbit", author: str = "J.R.R. Tolkien") -> tuple[Shelf, Book]:
    pw = secrets.token_urlsafe(16)
    user_id = signup("book-edit-" + secrets.token_hex(4) + "@example.com", pw).user_id
    shelf = Shelf(user_id=user_id, name="Fiction")
    db.add(shelf)
    db.commit()
    book = Book(shelf_id=shelf.id, title=title, author=author, is_read=False)
    db.add(book)
    db.commit()
    return shelf, book


def test_ac028_updates_title_and_author_and_keeps_the_books_shelf():
    with SessionLocal() as db:
        shelf, book = _book(db)

        result = update_book(db, book, "The Hobbit (Revised)", "J. R. R. Tolkien", None)

        assert result.title == "The Hobbit (Revised)"
        assert result.author == "J. R. R. Tolkien"
        assert book.shelf_id == shelf.id


def test_ac028_persists_the_update_in_the_database():
    with SessionLocal() as db:
        _shelf, book = _book(db)
        book_id = book.id

        update_book(db, book, "New Title", "New Author", None)

    with SessionLocal() as db:
        reloaded = db.get(Book, book_id)
        assert reloaded.title == "New Title"
        assert reloaded.author == "New Author"


def test_ac029_rejects_an_empty_title_and_leaves_the_book_unchanged():
    with SessionLocal() as db:
        _shelf, book = _book(db)

        try:
            update_book(db, book, "", "J.R.R. Tolkien", None)
            raise AssertionError("expected BookError")
        except BookError as exc:
            assert exc.error_code == TITLE_AND_AUTHOR_REQUIRED

        assert book.title == "The Hobbit"
        assert book.author == "J.R.R. Tolkien"


def test_ac029_rejects_an_empty_author_and_leaves_the_book_unchanged():
    with SessionLocal() as db:
        _shelf, book = _book(db)

        try:
            update_book(db, book, "The Hobbit", "", None)
            raise AssertionError("expected BookError")
        except BookError as exc:
            assert exc.error_code == TITLE_AND_AUTHOR_REQUIRED

        assert book.title == "The Hobbit"
        assert book.author == "J.R.R. Tolkien"


def test_ac029_rejects_a_title_that_is_only_whitespace():
    with SessionLocal() as db:
        _shelf, book = _book(db)

        try:
            update_book(db, book, "   ", "J.R.R. Tolkien", None)
            raise AssertionError("expected BookError")
        except BookError as exc:
            assert exc.error_code == TITLE_AND_AUTHOR_REQUIRED


def test_ac029_rejects_both_title_and_author_missing():
    with SessionLocal() as db:
        _shelf, book = _book(db)

        try:
            update_book(db, book, "", "", None)
            raise AssertionError("expected BookError")
        except BookError as exc:
            assert exc.error_code == TITLE_AND_AUTHOR_REQUIRED

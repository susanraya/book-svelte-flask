"""Unit tests for the per-shelf book limit (AC-031, AC-032, AC-033)."""

import secrets

from app.auth.service import signup
from app.config import MAX_BOOKS_PER_SHELF as CONFIG_MAX_BOOKS_PER_SHELF
from app.database import Base, SessionLocal, engine
from app.models import Book, Shelf
from app.shelves.service import (
    MAX_BOOKS_PER_SHELF,
    ShelfError,
    add_book,
    create_shelf,
    delete_shelf,
    list_books,
)

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def _signed_up_user(email: str) -> str:
    """Create an account and return its user_id."""
    pw = secrets.token_urlsafe(16)
    return signup(email, pw).user_id


def _fill_shelf(db, shelf_row, count: int) -> None:
    for i in range(count):
        add_book(db, shelf_row, f"Book {i}", "Some Author")


def test_ac031_rejects_adding_a_book_once_the_shelf_holds_the_configured_max():
    user_id = _signed_up_user("dana.limit1@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Classics")
        shelf_row = db.get(Shelf, shelf.id)
        _fill_shelf(db, shelf_row, MAX_BOOKS_PER_SHELF)

        try:
            add_book(db, shelf_row, "The Great Gatsby", "F. Scott Fitzgerald")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "shelf_full"

        books = list_books(db, shelf_row)
        assert len(books) == MAX_BOOKS_PER_SHELF
        assert all(b.title != "The Great Gatsby" for b in books)


def test_ac032_default_limit_is_fifty_when_not_overridden():
    assert CONFIG_MAX_BOOKS_PER_SHELF == 50
    assert MAX_BOOKS_PER_SHELF == CONFIG_MAX_BOOKS_PER_SHELF


def test_ac032_shelf_creation_cannot_set_a_custom_per_shelf_limit():
    user_id = _signed_up_user("dana.limit2@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Mystery")
        shelf_row = db.get(Shelf, shelf.id)

        # Nothing in the Shelf model stores a per-shelf limit: the same
        # configured value applies regardless of anything a client sends.
        assert not hasattr(shelf_row, "max_books")

        _fill_shelf(db, shelf_row, MAX_BOOKS_PER_SHELF)

        try:
            add_book(db, shelf_row, "Gone Girl", "Gillian Flynn")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "shelf_full"

        assert len(list_books(db, shelf_row)) == MAX_BOOKS_PER_SHELF


def test_ac033_adding_succeeds_again_after_a_deletion_drops_below_the_limit():
    user_id = _signed_up_user("dana.limit3@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Classics")
        shelf_row = db.get(Shelf, shelf.id)
        _fill_shelf(db, shelf_row, MAX_BOOKS_PER_SHELF)

        old_book = db.query(Book).filter(Book.shelf_id == shelf.id).first()
        old_book_id = old_book.id
        db.delete(old_book)
        db.commit()

        assert len(list_books(db, shelf_row)) == MAX_BOOKS_PER_SHELF - 1

        book = add_book(db, shelf_row, "Brave New World", "Aldous Huxley")

        books = list_books(db, shelf_row)
        assert len(books) == MAX_BOOKS_PER_SHELF
        assert any(b.id == book.id and b.title == "Brave New World" for b in books)
        assert all(b.id != old_book_id for b in books)


def test_ac033_deleting_an_entire_shelf_does_not_affect_other_shelves_limit():
    user_id = _signed_up_user("dana.limit4@example.com")

    with SessionLocal() as db:
        full_shelf = create_shelf(db, user_id, "Full Shelf")
        full_shelf_row = db.get(Shelf, full_shelf.id)
        _fill_shelf(db, full_shelf_row, MAX_BOOKS_PER_SHELF)

        other_shelf = create_shelf(db, user_id, "Other Shelf")
        other_shelf_row = db.get(Shelf, other_shelf.id)
        book = add_book(db, other_shelf_row, "Dune", "Frank Herbert")
        assert book.title == "Dune"

        delete_shelf(db, full_shelf_row)
        assert db.get(Shelf, full_shelf.id) is None

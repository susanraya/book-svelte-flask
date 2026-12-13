"""Unit tests for the add-book service logic (AC-022, AC-023)."""

import secrets

from app.auth.service import signup
from app.database import Base, SessionLocal, engine
from app.models import Book, Shelf
from app.shelves.service import (
    MAX_BOOKS_PER_SHELF,
    ShelfError,
    add_book,
    create_shelf,
)

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def _signed_up_user(email: str) -> str:
    """Create an account and return its user_id."""
    pw = secrets.token_urlsafe(16)
    return signup(email, pw).user_id


def test_ac022_adds_a_book_with_title_and_author_as_not_read():
    user_id = _signed_up_user("alice.books1@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Fiction")
        shelf_row = db.get(Shelf, shelf.id)
        book = add_book(db, shelf_row, "Dune", "Frank Herbert")

        assert book.title == "Dune"
        assert book.author == "Frank Herbert"
        assert book.is_read is False

        stored = db.get(Book, book.id)
        assert stored is not None
        assert stored.shelf_id == shelf.id
        assert stored.is_read is False


def test_ac023_rejects_a_missing_title():
    user_id = _signed_up_user("alice.books2@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Fiction")
        shelf_row = db.get(Shelf, shelf.id)

        try:
            add_book(db, shelf_row, "", "Frank Herbert")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "title_and_author_required"

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == 0


def test_ac023_rejects_a_missing_author():
    user_id = _signed_up_user("alice.books3@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Fiction")
        shelf_row = db.get(Shelf, shelf.id)

        try:
            add_book(db, shelf_row, "Dune", "")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "title_and_author_required"

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == 0


def test_ac023_rejects_missing_title_and_author():
    user_id = _signed_up_user("alice.books4@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Fiction")
        shelf_row = db.get(Shelf, shelf.id)

        try:
            add_book(db, shelf_row, "  ", "  ")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "title_and_author_required"

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == 0


def test_ac022_rejects_adding_a_book_when_the_shelf_is_full():
    user_id = _signed_up_user("bob.books1@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Classics")
        shelf_row = db.get(Shelf, shelf.id)

        for i in range(MAX_BOOKS_PER_SHELF):
            add_book(db, shelf_row, f"Book {i}", "Some Author")

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == MAX_BOOKS_PER_SHELF

        try:
            add_book(db, shelf_row, "New Book", "Some Author")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "shelf_full"

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == MAX_BOOKS_PER_SHELF


def test_ac022_a_shelf_well_below_the_cap_accepts_more_books():
    user_id = _signed_up_user("alice.books5@example.com")

    with SessionLocal() as db:
        shelf = create_shelf(db, user_id, "Fiction")
        shelf_row = db.get(Shelf, shelf.id)

        add_book(db, shelf_row, "Dune", "Frank Herbert")
        add_book(db, shelf_row, "Foundation", "Isaac Asimov")

        assert db.query(Book).filter(Book.shelf_id == shelf.id).count() == 2

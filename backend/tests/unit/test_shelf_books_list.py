"""Unit tests for GET /shelves/{shelf_id}/books: newest-first book listing
(AC-024, AC-025)."""

import secrets

from app import create_app
from app.auth.service import signup
from app.database import Base, engine

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)

client = create_app().test_client()


def _signed_up_user(email: str) -> str:
    """Create an account and return its session token."""
    pw = secrets.token_urlsafe(16)
    return signup(email, pw).session_token


def _create_shelf(tok: str, name: str) -> str:
    response = client.post(
        "/shelves", json={"name": name}, headers={"Authorization": f"Bearer {tok}"}
    )
    return response.get_json()["id"]


def _add_book(tok: str, shelf_id: str, title: str, author: str) -> str:
    response = client.post(
        "/shelves/" + shelf_id + "/books",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )
    return response.get_json()["id"]


def _mark_read(tok: str, book_id: str) -> None:
    client.patch(
        "/books/" + book_id,
        json={"title": "1984", "author": "George Orwell", "is_read": True},
        headers={"Authorization": f"Bearer {tok}"},
    )


def test_ac024_lists_books_newest_first_with_title_author_and_read_status():
    tok = _signed_up_user("maria.books1@example.com")
    shelf_id = _create_shelf(tok, "Classics")

    _add_book(tok, shelf_id, "Moby Dick", "Herman Melville")
    book_2 = _add_book(tok, shelf_id, "1984", "George Orwell")
    _mark_read(tok, book_2)
    _add_book(tok, shelf_id, "Brave New World", "Aldous Huxley")

    response = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 200
    books = response.get_json()["books"]
    assert [b["title"] for b in books] == ["Brave New World", "1984", "Moby Dick"]
    assert [b["author"] for b in books] == [
        "Aldous Huxley",
        "George Orwell",
        "Herman Melville",
    ]
    assert [b["is_read"] for b in books] == [False, True, False]


def test_ac025_an_empty_shelf_returns_an_empty_list_and_no_error():
    tok = _signed_up_user("zoe.books1@example.com")
    shelf_id = _create_shelf(tok, "Empty Shelf")

    response = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 200
    assert response.get_json()["books"] == []


def test_ac024_service_returns_books_newest_first():
    from app.database import SessionLocal
    from app.models import Shelf
    from app.shelves.service import list_books

    tok = _signed_up_user("dave.books1@example.com")
    shelf_id = _create_shelf(tok, "Service Shelf")
    _add_book(tok, shelf_id, "Old Book", "Author One")
    _add_book(tok, shelf_id, "New Book", "Author Two")

    with SessionLocal() as db:
        shelf = db.get(Shelf, shelf_id)
        results = list_books(db, shelf)

    assert [r.title for r in results] == ["New Book", "Old Book"]


def test_ac025_service_returns_an_empty_list_for_a_shelf_with_no_books():
    from app.database import SessionLocal
    from app.models import Shelf
    from app.shelves.service import list_books

    tok = _signed_up_user("carol.books1@example.com")
    shelf_id = _create_shelf(tok, "Empty Service Shelf")

    with SessionLocal() as db:
        shelf = db.get(Shelf, shelf_id)
        results = list_books(db, shelf)

    assert results == []

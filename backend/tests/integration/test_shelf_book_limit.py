"""Integration tests for US-014 (enforce the per-shelf book limit).

Covers AC-031 (a shelf already holding MAX_BOOKS_PER_SHELF books refuses a new book with
an in-page message saying the shelf is full), AC-032 (the configured MAX_BOOKS_PER_SHELF,
defaulting to 50, applies to every shelf and cannot be overridden per shelf by end users)
and AC-033 (a full shelf that drops below the limit after a deletion accepts a new book).
"""

import secrets

from app import create_app

client = create_app().test_client()


def _signup(email: str) -> str:
    pwd = secrets.token_urlsafe(16)
    response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert response.status_code == 201
    return response.get_json()["session_token"]


def _create_shelf(tok: str, name: str, **extra) -> str:
    payload = {"name": name}
    payload.update(extra)
    response = client.post("/shelves", json=payload, headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 201
    return response.get_json()["id"]


def _add_book(tok: str, shelf_id: str, title: str, author: str):
    return client.post(
        f"/shelves/{shelf_id}/books",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )


def _books(tok: str, shelf_id: str):
    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 200
    return response.get_json()["books"]


def _delete_book(tok: str, book_id: str):
    return client.delete(f"/books/{book_id}", headers={"Authorization": f"Bearer {tok}"})


def test_tc076_add_book_to_a_full_shelf_is_rejected() -> None:
    tok = _signup("dana.shelflimit.tc076@example.com")
    shelf_id = _create_shelf(tok, "Classics")

    for i in range(50):
        response = _add_book(tok, shelf_id, f"Book {i}", f"Author {i}")
        assert response.status_code == 201

    before_books = _books(tok, shelf_id)
    assert len(before_books) == 50

    response = _add_book(tok, shelf_id, "The Great Gatsby", "F. Scott Fitzgerald")

    assert response.status_code != 201
    body = response.get_json()
    assert "full" in body["message"].lower()

    after_books = _books(tok, shelf_id)
    assert len(after_books) == 50
    titles_authors = [(b["title"], b["author"]) for b in after_books]
    assert ("The Great Gatsby", "F. Scott Fitzgerald") not in titles_authors


def test_tc078_shelf_limit_cannot_be_overridden_per_shelf_and_uses_the_configured_default() -> None:
    tok = _signup("dana.shelflimit.tc078@example.com")
    shelf_id = _create_shelf(tok, "Mystery", max_books=5)

    for i in range(50):
        response = _add_book(tok, shelf_id, f"Book {i}", f"Author {i}")
        assert response.status_code == 201

    response = _add_book(tok, shelf_id, "Gone Girl", "Gillian Flynn")

    assert response.status_code != 201
    body = response.get_json()
    assert "full" in body["message"].lower()

    books = _books(tok, shelf_id)
    assert len(books) == 50
    titles_authors = [(b["title"], b["author"]) for b in books]
    assert ("Gone Girl", "Gillian Flynn") not in titles_authors


def test_tc080_adding_a_book_succeeds_after_deleting_one_from_a_full_shelf() -> None:
    tok = _signup("dana.shelflimit.tc080@example.com")
    shelf_id = _create_shelf(tok, "Classics")

    old_book_id = _add_book(tok, shelf_id, "Old Book", "Some Author").get_json()["id"]
    for i in range(49):
        response = _add_book(tok, shelf_id, f"Book {i}", f"Author {i}")
        assert response.status_code == 201

    before_books = _books(tok, shelf_id)
    assert len(before_books) == 50

    delete_response = _delete_book(tok, old_book_id)
    assert delete_response.status_code == 204

    after_delete_books = _books(tok, shelf_id)
    assert len(after_delete_books) == 49

    response = _add_book(tok, shelf_id, "Brave New World", "Aldous Huxley")

    assert response.status_code == 201

    after_books = _books(tok, shelf_id)
    assert len(after_books) == 50
    titles_authors = [(b["title"], b["author"]) for b in after_books]
    assert ("Brave New World", "Aldous Huxley") in titles_authors
    assert ("Old Book", "Some Author") not in titles_authors

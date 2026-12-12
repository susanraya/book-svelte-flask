"""Integration tests for US-012 (edit a book's title and author).

Covers AC-028 (editing title and author keeps the book on its shelf) and AC-029
(clearing the title or the author on save is refused with a required-fields message).
"""

import secrets

from app import create_app

client = create_app().test_client()


def _signup(email: str) -> str:
    pwd = secrets.token_urlsafe(16)
    response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert response.status_code == 201
    return response.get_json()["session_token"]


def _create_shelf(tok: str, name: str) -> str:
    response = client.post(
        "/shelves", json={"name": name}, headers={"Authorization": f"Bearer {tok}"}
    )
    assert response.status_code == 201
    return response.get_json()["id"]


def _add_book(tok: str, shelf_id: str, title: str, author: str) -> str:
    response = client.post(
        f"/shelves/{shelf_id}/books",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert response.status_code == 201
    return response.get_json()["id"]


def _edit_book(tok: str, book_id: str, title: str, author: str):
    return client.patch(
        f"/books/{book_id}",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )


def _books(tok: str, shelf_id: str):
    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 200
    return response.get_json()["books"]


def test_tc064_edit_title_and_author_keeps_book_on_same_shelf() -> None:
    tok = _signup("alice.booksedit.tc064@example.com")
    shelf_id = _create_shelf(tok, "Fiction")
    book_id = _add_book(tok, shelf_id, "The Hobbit", "J.R.R. Tolkien")

    response = _edit_book(tok, book_id, "The Hobbit (Revised)", "J. R. R. Tolkien")

    assert response.status_code == 200
    body = response.get_json()
    assert body["title"] == "The Hobbit (Revised)"
    assert body["author"] == "J. R. R. Tolkien"

    books = _books(tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "The Hobbit (Revised)"
    assert book["author"] == "J. R. R. Tolkien"


def test_tc066_editing_a_book_owned_by_another_account_is_refused() -> None:
    alice_tok = _signup("alice.booksedit.tc066@example.com")
    bob_tok = _signup("bob.booksedit.tc066@example.com")
    shelf_id = _create_shelf(bob_tok, "Classics")
    book_id = _add_book(bob_tok, shelf_id, "Moby Dick", "Herman Melville")

    response = _edit_book(alice_tok, book_id, "Hacked Title", "Hacked Author")

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books = _books(bob_tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "Moby Dick"
    assert book["author"] == "Herman Melville"


def test_tc067_clearing_the_title_on_save_is_rejected() -> None:
    tok = _signup("alice.booksedit.tc067@example.com")
    shelf_id = _create_shelf(tok, "Fiction")
    book_id = _add_book(tok, shelf_id, "The Hobbit", "J.R.R. Tolkien")

    response = _edit_book(tok, book_id, "", "J.R.R. Tolkien")

    assert response.status_code == 400
    body = response.get_json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books = _books(tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "The Hobbit"
    assert book["author"] == "J.R.R. Tolkien"


def test_tc068_clearing_the_author_on_save_is_rejected() -> None:
    tok = _signup("alice.booksedit.tc068@example.com")
    shelf_id = _create_shelf(tok, "Fiction")
    book_id = _add_book(tok, shelf_id, "The Hobbit", "J.R.R. Tolkien")

    response = _edit_book(tok, book_id, "The Hobbit", "")

    assert response.status_code == 400
    body = response.get_json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books = _books(tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "The Hobbit"
    assert book["author"] == "J.R.R. Tolkien"

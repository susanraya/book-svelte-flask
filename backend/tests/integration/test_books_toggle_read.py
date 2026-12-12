"""Integration tests for US-011 (toggle a book between read and not-read).

Covers AC-026 (toggling a not-read book marks it read) and AC-027 (toggling a read
book marks it not-read).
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


def _toggle_read(tok: str, book_id: str, is_read: bool):
    return client.patch(
        f"/books/{book_id}",
        json={"is_read": is_read},
        headers={"Authorization": f"Bearer {tok}"},
    )


def _books(tok: str, shelf_id: str):
    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 200
    return response.get_json()["books"]


def test_tc058_toggle_a_not_read_book_to_read() -> None:
    tok = _signup("maria.toggleread.tc058@example.com")
    shelf_id = _create_shelf(tok, "To Read")
    book_id = _add_book(tok, shelf_id, "Dune", "Frank Herbert")

    response = _toggle_read(tok, book_id, True)

    assert response.status_code == 200
    body = response.get_json()
    assert body["is_read"] is True

    books = _books(tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "Dune"
    assert book["author"] == "Frank Herbert"
    assert book["is_read"] is True


def test_tc059_toggle_a_non_existent_book_returns_not_found() -> None:
    tok = _signup("maria.toggleread.tc059@example.com")

    response = _toggle_read(tok, "B-999", True)

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"


def test_tc061_cannot_toggle_another_persons_book() -> None:
    maria_tok = _signup("maria.toggleread.tc061@example.com")
    liam_tok = _signup("liam.toggleread.tc061@example.com")
    shelf_id = _create_shelf(liam_tok, "Thrillers")
    book_id = _add_book(liam_tok, shelf_id, "Gone Girl", "Gillian Flynn")

    response = _toggle_read(maria_tok, book_id, True)

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books = _books(liam_tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "Gone Girl"
    assert book["author"] == "Gillian Flynn"
    assert book["is_read"] is False


def test_tc062_toggle_a_read_book_to_not_read() -> None:
    tok = _signup("maria.toggleread.tc062@example.com")
    shelf_id = _create_shelf(tok, "To Read")
    book_id = _add_book(tok, shelf_id, "Sapiens", "Yuval Noah Harari")
    mark_read_response = _toggle_read(tok, book_id, True)
    assert mark_read_response.status_code == 200

    response = _toggle_read(tok, book_id, False)

    assert response.status_code == 200
    body = response.get_json()
    assert body["is_read"] is False

    books = _books(tok, shelf_id)
    book = next(b for b in books if b["id"] == book_id)
    assert book["title"] == "Sapiens"
    assert book["author"] == "Yuval Noah Harari"
    assert book["is_read"] is False

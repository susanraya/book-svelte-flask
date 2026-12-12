"""Integration tests for US-010 (view books on a shelf newest-first).

Covers AC-024 (a shelf's books are listed newest-first, each with title, author and read
status) and AC-025 (a shelf with no books returns an empty book list without an error).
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


def _mark_read(tok: str, book_id: str) -> None:
    response = client.patch(
        f"/books/{book_id}",
        json={"is_read": True},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert response.status_code == 200


def test_tc050_list_books_on_a_shelf_newest_first_with_details() -> None:
    tok = _signup("maria.shelfbooks.tc050@example.com")
    shelf_id = _create_shelf(tok, "Classics")

    book1_id = _add_book(tok, shelf_id, "Moby Dick", "Herman Melville")
    book2_id = _add_book(tok, shelf_id, "1984", "George Orwell")
    book3_id = _add_book(tok, shelf_id, "Brave New World", "Aldous Huxley")

    _mark_read(tok, book2_id)

    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})

    assert response.status_code == 200
    books = response.get_json()["books"]
    assert len(books) == 3

    assert books[0]["id"] == book3_id
    assert books[0]["title"] == "Brave New World"
    assert books[0]["author"] == "Aldous Huxley"
    assert books[0]["is_read"] is False

    assert books[1]["id"] == book2_id
    assert books[1]["title"] == "1984"
    assert books[1]["author"] == "George Orwell"
    assert books[1]["is_read"] is True

    assert books[2]["id"] == book1_id
    assert books[2]["title"] == "Moby Dick"
    assert books[2]["author"] == "Herman Melville"
    assert books[2]["is_read"] is False


def test_tc052_list_books_on_an_empty_shelf() -> None:
    tok = _signup("zoe.shelfbooks.tc052@example.com")
    shelf_id = _create_shelf(tok, "Empty Shelf")

    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})

    assert response.status_code == 200
    body = response.get_json()
    assert body["books"] == []

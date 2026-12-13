"""Integration tests for US-009 (add a book to a shelf).

Covers AC-022 (adding a book with a title and author to a non-full, owned shelf adds it
with a not-read status) and AC-023 (submitting without a title or without an author is
refused with a message that title and author are required).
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


def _add_book(tok: str, shelf_id: str, title: str, author: str):
    return client.post(
        f"/shelves/{shelf_id}/books",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )


def _books(tok: str, shelf_id: str):
    return client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})


def test_tc092_add_a_book_with_title_and_author_to_a_shelf_that_is_not_full() -> None:
    tok = _signup("alice.addbook.tc092@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = _add_book(tok, shelf_id, "Dune", "Frank Herbert")

    assert response.status_code == 201
    body = response.get_json()
    assert body["title"] == "Dune"
    assert body["author"] == "Frank Herbert"
    assert body["is_read"] is False

    books_response = _books(tok, shelf_id)
    assert books_response.status_code == 200
    books = books_response.get_json()["books"]
    assert len(books) == 1
    assert books[0]["title"] == "Dune"
    assert books[0]["author"] == "Frank Herbert"
    assert books[0]["is_read"] is False


def test_tc094_cannot_add_a_book_when_the_shelf_is_full() -> None:
    tok = _signup("bob.addbook.tc094@example.com")
    shelf_id = _create_shelf(tok, "Classics")

    for i in range(50):
        response = _add_book(tok, shelf_id, f"Book {i}", f"Author {i}")
        assert response.status_code == 201

    before_books = _books(tok, shelf_id).get_json()["books"]
    assert len(before_books) == 50

    response = _add_book(tok, shelf_id, "New Book", "Some Author")

    assert response.status_code != 201
    body = response.get_json()
    assert "full" in body["message"].lower()

    after_books = _books(tok, shelf_id).get_json()["books"]
    assert len(after_books) == 50
    titles = [book["title"] for book in after_books]
    assert "New Book" not in titles


def test_tc096_cannot_add_a_book_to_a_shelf_owned_by_another_person() -> None:
    alice_tok = _signup("alice.addbook.tc096@example.com")
    bob_tok = _signup("bob.addbook.tc096@example.com")
    shelf_id = _create_shelf(alice_tok, "Fiction")

    response = _add_book(bob_tok, shelf_id, "Dune", "Frank Herbert")

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    bob_books_response = _books(bob_tok, shelf_id)
    assert bob_books_response.status_code == 404

    alice_books_response = _books(alice_tok, shelf_id)
    assert alice_books_response.status_code == 200
    assert alice_books_response.get_json()["books"] == []


def test_tc098_cannot_add_a_book_missing_a_title() -> None:
    tok = _signup("alice.addbook.tc098@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = _add_book(tok, shelf_id, "", "Frank Herbert")

    assert response.status_code == 400
    body = response.get_json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = _books(tok, shelf_id)
    assert books_response.status_code == 200
    assert books_response.get_json()["books"] == []


def test_tc099_cannot_add_a_book_missing_an_author() -> None:
    tok = _signup("alice.addbook.tc099@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = _add_book(tok, shelf_id, "Dune", "")

    assert response.status_code == 400
    body = response.get_json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = _books(tok, shelf_id)
    assert books_response.status_code == 200
    assert books_response.get_json()["books"] == []


def test_tc100_cannot_add_a_book_missing_both_title_and_author() -> None:
    tok = _signup("alice.addbook.tc100@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = _add_book(tok, shelf_id, "", "")

    assert response.status_code == 400
    body = response.get_json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = _books(tok, shelf_id)
    assert books_response.status_code == 200
    assert books_response.get_json()["books"] == []

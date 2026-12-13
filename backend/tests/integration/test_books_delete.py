"""Integration tests for US-013 (delete a book).

Covers AC-030 (deleting an owned book removes it from its shelf and it no longer
appears in the shelf's book list).
"""

import secrets

from app import create_app

client = create_app().test_client()


def _signup(email: str) -> str:
    pwd = secrets.token_urlsafe(16)
    response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert response.status_code == 201
    return response.get_json()["session_token"]


def _login(email: str, pwd: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": pwd})
    assert response.status_code == 200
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


def _books(tok: str, shelf_id: str):
    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 200
    return response.get_json()["books"]


def _delete_book(tok: str, book_id: str):
    return client.delete(f"/books/{book_id}", headers={"Authorization": f"Bearer {tok}"})


def test_tc054_delete_an_owned_book_removes_it_from_its_shelf() -> None:
    email = "alice.booksdelete.tc054@example.com"
    pwd = secrets.token_urlsafe(16)
    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    tok = signup_response.get_json()["session_token"]

    shelf_id = _create_shelf(tok, "Sci-Fi")
    book_id = _add_book(tok, shelf_id, "Dune", "Frank Herbert")

    response = _delete_book(tok, book_id)

    assert response.status_code == 204

    books = _books(tok, shelf_id)
    titles_authors = [(b["title"], b["author"]) for b in books]
    assert ("Dune", "Frank Herbert") not in titles_authors
    assert books == []


def test_tc055_deleting_a_book_owned_by_another_person_is_refused() -> None:
    alice_email = "alice.booksdelete.tc055@example.com"
    alice_pwd = secrets.token_urlsafe(16)
    signup_response = client.post(
        "/auth/signup", json={"email": alice_email, "password": alice_pwd}
    )
    assert signup_response.status_code == 201
    alice_tok = signup_response.get_json()["session_token"]

    shelf_id = _create_shelf(alice_tok, "Sci-Fi")
    book_id = _add_book(alice_tok, shelf_id, "Dune", "Frank Herbert")

    bob_tok = _signup("bob.booksdelete.tc055@example.com")

    response = _delete_book(bob_tok, book_id)

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    alice_session_tok = _login(alice_email, alice_pwd)

    books = _books(alice_session_tok, shelf_id)
    titles_authors = [(b["title"], b["author"]) for b in books]
    assert ("Dune", "Frank Herbert") in titles_authors


def test_tc056_deleting_a_book_id_that_does_not_exist_returns_not_found() -> None:
    tok = _signup("alice.booksdelete.tc056@example.com")

    response = _delete_book(tok, "BK-999")

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

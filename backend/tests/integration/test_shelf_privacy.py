"""Integration tests for US-005 (see only my own shelves and books).

Covers AC-010 (a person's shelf list holds only their own shelves), AC-011 (requesting
another person's shelf or book returns not found and reveals nothing) and AC-012 (editing,
deleting or adding to another person's shelf or book is refused and returns not found).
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
        "/shelves",
        json={"name": name},
        headers={"Authorization": f"Bearer {tok}"},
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


def test_tc039_person_sees_only_their_own_shelves() -> None:
    alice_tok = _signup("alice.c1@example.com")
    _create_shelf(alice_tok, "Sci-Fi")

    bob_tok = _signup("bob.c1@example.com")
    _create_shelf(bob_tok, "Fantasy")

    response = client.get("/shelves", headers={"Authorization": f"Bearer {alice_tok}"})

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.get_json()["shelves"]]
    assert names == ["Sci-Fi"]
    assert "Fantasy" not in names


def test_tc041_requesting_another_persons_shelf_returns_not_found() -> None:
    alice_tok = _signup("alice.c2@example.com")
    bob_tok = _signup("bob.c2@example.com")
    shelf_id = _create_shelf(bob_tok, "Mystery")

    response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"


def test_tc042_requesting_another_persons_book_returns_not_found_and_reveals_no_book_data() -> None:
    alice_tok = _signup("alice.c11@example.com")
    bob_tok = _signup("bob.c11@example.com")
    shelf_id = _create_shelf(bob_tok, "Poetry")
    _add_book(bob_tok, shelf_id, "Leaves of Grass", "Walt Whitman")

    response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    raw_text = response.get_data(as_text=True)
    assert "Leaves of Grass" not in raw_text
    assert "Walt Whitman" not in raw_text


def test_tc044_renaming_another_persons_shelf_is_refused() -> None:
    alice_tok = _signup("alice.c3@example.com")
    bob_tok = _signup("bob.c3@example.com")
    shelf_id = _create_shelf(bob_tok, "History")

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": "Stolen"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {bob_tok}"})
    names = [shelf["name"] for shelf in shelves_response.get_json()["shelves"]]
    assert "History" in names


def test_tc045_deleting_another_persons_shelf_is_refused() -> None:
    alice_tok = _signup("alice.c4@example.com")
    bob_tok = _signup("bob.c4@example.com")
    shelf_id = _create_shelf(bob_tok, "Travel")

    response = client.delete(
        f"/shelves/{shelf_id}", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {bob_tok}"})
    names = [shelf["name"] for shelf in shelves_response.get_json()["shelves"]]
    assert "Travel" in names


def test_tc046_adding_a_book_to_another_persons_shelf_is_refused() -> None:
    alice_tok = _signup("alice.c5@example.com")
    bob_tok = _signup("bob.c5@example.com")
    shelf_id = _create_shelf(bob_tok, "Cooking")

    response = client.post(
        f"/shelves/{shelf_id}/books",
        json={"title": "Hacked Book", "author": "Nobody"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books_response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    assert books_response.status_code == 200
    assert books_response.get_json()["books"] == []


def test_tc047_editing_another_persons_book_is_refused() -> None:
    alice_tok = _signup("alice.c6@example.com")
    bob_tok = _signup("bob.c6@example.com")
    shelf_id = _create_shelf(bob_tok, "Classics")
    book_id = _add_book(bob_tok, shelf_id, "Moby Dick", "Herman Melville")

    response = client.patch(
        f"/books/{book_id}",
        json={"title": "Hacked Title", "author": "Hacker"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books_response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    book = next(b for b in books_response.get_json()["books"] if b["id"] == book_id)
    assert book["title"] == "Moby Dick"
    assert book["author"] == "Herman Melville"


def test_tc048_deleting_another_persons_book_is_refused() -> None:
    alice_tok = _signup("alice.c7@example.com")
    bob_tok = _signup("bob.c7@example.com")
    shelf_id = _create_shelf(bob_tok, "Classics")
    book_id = _add_book(bob_tok, shelf_id, "Moby Dick", "Herman Melville")

    response = client.delete(f"/books/{book_id}", headers={"Authorization": f"Bearer {alice_tok}"})

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books_response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    ids = [b["id"] for b in books_response.get_json()["books"]]
    assert book_id in ids

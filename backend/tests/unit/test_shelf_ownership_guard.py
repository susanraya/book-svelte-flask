"""Unit tests for the not-found guard on another person's shelves and books
(AC-011, AC-012, NFR-001)."""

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


def _bob_shelf_with_book(bob_tok: str) -> tuple[str, str]:
    headers = {"Authorization": f"Bearer {bob_tok}"}
    shelf_resp = client.post("/shelves", json={"name": "Poetry"}, headers=headers)
    shelf_id = shelf_resp.get_json()["id"]
    book_resp = client.post(
        "/shelves/" + shelf_id + "/books",
        json={"title": "Leaves of Grass", "author": "Walt Whitman"},
        headers=headers,
    )
    book_id = book_resp.get_json()["id"]
    return shelf_id, book_id


def test_ac011_getting_another_persons_shelf_books_is_not_found():
    alice_tok = _signed_up_user("alice.guard1@example.com")
    bob_tok = _signed_up_user("bob.guard1@example.com")
    shelf_id, _book_id = _bob_shelf_with_book(bob_tok)

    response = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "shelf_not_found"


def test_ac011_not_found_response_reveals_no_book_details():
    alice_tok = _signed_up_user("alice.guard2@example.com")
    bob_tok = _signed_up_user("bob.guard2@example.com")
    shelf_id, _book_id = _bob_shelf_with_book(bob_tok)

    response = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    body = str(response.get_data())
    assert "Leaves of Grass" not in body
    assert "Walt Whitman" not in body


def test_ac011_requesting_an_unknown_shelf_id_is_also_not_found():
    alice_tok = _signed_up_user("alice.guard3@example.com")

    response = client.get(
        "/shelves/does-not-exist/books", headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "shelf_not_found"


def test_ac012_renaming_another_persons_shelf_is_refused_and_leaves_it_unchanged():
    alice_tok = _signed_up_user("alice.guard4@example.com")
    bob_tok = _signed_up_user("bob.guard4@example.com")
    shelf_resp = client.post(
        "/shelves", json={"name": "History"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )
    shelf_id = shelf_resp.get_json()["id"]

    response = client.patch(
        "/shelves/" + shelf_id,
        json={"name": "Stolen"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "shelf_not_found"

    listing = client.get("/shelves", headers={"Authorization": f"Bearer {bob_tok}"})
    assert [s["name"] for s in listing.get_json()["shelves"]] == ["History"]


def test_ac012_deleting_another_persons_shelf_is_refused_and_leaves_it_intact():
    alice_tok = _signed_up_user("alice.guard5@example.com")
    bob_tok = _signed_up_user("bob.guard5@example.com")
    shelf_resp = client.post(
        "/shelves", json={"name": "Travel"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )
    shelf_id = shelf_resp.get_json()["id"]

    response = client.delete(
        "/shelves/" + shelf_id, headers={"Authorization": f"Bearer {alice_tok}"}
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "shelf_not_found"

    listing = client.get("/shelves", headers={"Authorization": f"Bearer {bob_tok}"})
    assert "Travel" in [s["name"] for s in listing.get_json()["shelves"]]


def test_ac012_adding_a_book_to_another_persons_shelf_is_refused():
    alice_tok = _signed_up_user("alice.guard6@example.com")
    bob_tok = _signed_up_user("bob.guard6@example.com")
    shelf_resp = client.post(
        "/shelves", json={"name": "Cooking"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )
    shelf_id = shelf_resp.get_json()["id"]

    response = client.post(
        "/shelves/" + shelf_id + "/books",
        json={"title": "Hacked Book", "author": "Nobody"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "shelf_not_found"

    listing = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    assert listing.get_json()["books"] == []


def test_ac012_editing_another_persons_book_is_refused_and_leaves_it_unchanged():
    alice_tok = _signed_up_user("alice.guard7@example.com")
    bob_tok = _signed_up_user("bob.guard7@example.com")
    shelf_resp = client.post(
        "/shelves", json={"name": "Classics"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )
    shelf_id = shelf_resp.get_json()["id"]
    book_resp = client.post(
        "/shelves/" + shelf_id + "/books",
        json={"title": "Moby Dick", "author": "Herman Melville"},
        headers={"Authorization": f"Bearer {bob_tok}"},
    )
    book_id = book_resp.get_json()["id"]

    response = client.patch(
        "/books/" + book_id,
        json={"title": "Hacked Title", "author": "Hacker"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "book_not_found"

    listing = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    books = listing.get_json()["books"]
    assert books[0]["title"] == "Moby Dick"
    assert books[0]["author"] == "Herman Melville"


def test_ac012_deleting_another_persons_book_is_refused_and_it_stays_on_the_shelf():
    alice_tok = _signed_up_user("alice.guard8@example.com")
    bob_tok = _signed_up_user("bob.guard8@example.com")
    shelf_resp = client.post(
        "/shelves", json={"name": "Classics 2"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )
    shelf_id = shelf_resp.get_json()["id"]
    book_resp = client.post(
        "/shelves/" + shelf_id + "/books",
        json={"title": "Moby Dick", "author": "Herman Melville"},
        headers={"Authorization": f"Bearer {bob_tok}"},
    )
    book_id = book_resp.get_json()["id"]

    response = client.delete("/books/" + book_id, headers={"Authorization": f"Bearer {alice_tok}"})

    assert response.status_code == 404
    assert response.get_json()["error"] == "book_not_found"

    listing = client.get(
        "/shelves/" + shelf_id + "/books", headers={"Authorization": f"Bearer {bob_tok}"}
    )
    assert len(listing.get_json()["books"]) == 1


def test_ac012_editing_an_unknown_book_id_is_not_found():
    alice_tok = _signed_up_user("alice.guard9@example.com")

    response = client.patch(
        "/books/does-not-exist",
        json={"title": "Anything", "author": "Anyone"},
        headers={"Authorization": f"Bearer {alice_tok}"},
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "book_not_found"

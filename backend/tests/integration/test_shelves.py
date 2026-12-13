"""Integration tests for US-006 (create a shelf) and US-007 (rename a shelf).

Covers AC-013 (creating a uniquely named shelf of 100 characters or fewer), AC-014
(duplicate shelf names are rejected), AC-015 (empty or over-long names are rejected),
AC-016 (there is no cap on the number of shelves per person), AC-017 (renaming to a
unique name of 100 characters or fewer succeeds), AC-018 (renaming to a name already
used by another of the owner's shelves is rejected) and AC-019 (renaming with an empty
or over-long name is rejected).
"""

import secrets

from app import create_app

client = create_app().test_client()


def _signup(email: str) -> str:
    pwd = secrets.token_urlsafe(16)
    response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert response.status_code == 201
    return response.get_json()["session_token"]


def _shelf_names(tok: str) -> list[str]:
    response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})
    assert response.status_code == 200
    return [shelf["name"] for shelf in response.get_json()["shelves"]]


def test_tc020_create_shelf_with_valid_unique_name_succeeds() -> None:
    tok = _signup("alice.shelves.tc020@example.com")

    response = client.post(
        "/shelves", json={"name": "Fiction"}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 201
    body = response.get_json()
    assert body["name"] == "Fiction"

    names = _shelf_names(tok)
    assert "Fiction" in names


def test_tc021_create_shelf_with_a_name_exactly_at_the_100_character_limit() -> None:
    tok = _signup("alice.shelves.tc021@example.com")
    name = "A" * 100

    response = client.post(
        "/shelves", json={"name": name}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 201
    body = response.get_json()
    assert body["name"] == name

    names = _shelf_names(tok)
    assert name in names


def test_tc023_create_shelf_with_a_name_already_in_use_fails() -> None:
    tok = _signup("alice.shelves.tc023@example.com")

    first_response = client.post(
        "/shelves", json={"name": "Fiction"}, headers={"Authorization": f"Bearer {tok}"}
    )
    assert first_response.status_code == 201

    response = client.post(
        "/shelves", json={"name": "Fiction"}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 409
    body = response.get_json()
    assert body["message"].lower() == "name is taken"

    names = _shelf_names(tok)
    assert names.count("Fiction") == 1


def test_tc025_create_shelf_with_empty_name_fails() -> None:
    tok = _signup("alice.shelves.tc025@example.com")

    before_names = _shelf_names(tok)

    response = client.post(
        "/shelves", json={"name": ""}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 400
    body = response.get_json()
    assert "required" in body["message"].lower()

    after_names = _shelf_names(tok)
    assert after_names == before_names


def test_tc026_create_shelf_with_name_longer_than_100_characters_fails() -> None:
    tok = _signup("alice.shelves.tc026@example.com")
    name = "B" * 101

    before_names = _shelf_names(tok)

    response = client.post(
        "/shelves", json={"name": name}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 400
    body = response.get_json()
    assert "100" in body["message"]

    after_names = _shelf_names(tok)
    assert after_names == before_names


def _create_shelf(tok: str, name: str) -> str:
    response = client.post(
        "/shelves", json={"name": name}, headers={"Authorization": f"Bearer {tok}"}
    )
    assert response.status_code == 201
    return response.get_json()["id"]


def test_tc082_rename_a_shelf_to_a_unique_new_name_succeeds() -> None:
    tok = _signup("alice.shelves.tc082@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": "Classic Novels"},
        headers={"Authorization": f"Bearer {tok}"},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["name"] == "Classic Novels"

    names = _shelf_names(tok)
    assert "Classic Novels" in names
    assert "Fiction" not in names


def test_tc084_rename_a_shelf_owned_by_another_person_is_refused() -> None:
    henry_tok = _signup("henry.shelves.tc084@example.com")
    shelf_id = _create_shelf(henry_tok, "Poetry")

    irene_tok = _signup("irene.shelves.tc084@example.com")

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": "Hijacked"},
        headers={"Authorization": f"Bearer {irene_tok}"},
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    names = _shelf_names(henry_tok)
    assert "Poetry" in names
    assert "Hijacked" not in names


def test_tc086_rename_a_shelf_to_a_name_already_used_by_another_of_the_owners_shelves() -> None:
    tok = _signup("bob.shelves.tc086@example.com")
    _create_shelf(tok, "Fiction")
    shelf_id = _create_shelf(tok, "Mystery")

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": "Fiction"},
        headers={"Authorization": f"Bearer {tok}"},
    )

    assert response.status_code == 409
    body = response.get_json()
    assert body["message"].lower() == "name is taken"

    names = _shelf_names(tok)
    assert "Mystery" in names
    assert names.count("Fiction") == 1


def test_tc088_rename_a_shelf_with_an_empty_name_is_rejected() -> None:
    tok = _signup("dave.shelves.tc088@example.com")
    shelf_id = _create_shelf(tok, "Fiction")

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": ""},
        headers={"Authorization": f"Bearer {tok}"},
    )

    assert response.status_code == 400
    body = response.get_json()
    assert "required" in body["message"].lower()
    assert "100" in body["message"]

    names = _shelf_names(tok)
    assert "Fiction" in names


def test_tc089_rename_a_shelf_with_a_name_over_100_characters_is_rejected() -> None:
    tok = _signup("eve.shelves.tc089@example.com")
    shelf_id = _create_shelf(tok, "Fiction")
    name = "A" * 101

    response = client.patch(
        f"/shelves/{shelf_id}",
        json={"name": name},
        headers={"Authorization": f"Bearer {tok}"},
    )

    assert response.status_code == 400
    body = response.get_json()
    assert "100" in body["message"]

    names = _shelf_names(tok)
    assert "Fiction" in names


def _add_book(tok: str, shelf_id: str, title: str, author: str) -> str:
    response = client.post(
        f"/shelves/{shelf_id}/books",
        json={"title": title, "author": author},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["is_read"] is False
    return body["id"]


def test_tc071_deleting_a_shelf_cascades_to_its_books() -> None:
    tok = _signup("luis.shelves.tc071@example.com")
    shelf_id = _create_shelf(tok, "Classics")
    _add_book(tok, shelf_id, "Dune", "Frank Herbert")
    _add_book(tok, shelf_id, "1984", "George Orwell")

    response = client.delete(f"/shelves/{shelf_id}", headers={"Authorization": f"Bearer {tok}"})

    assert response.status_code == 204

    names = _shelf_names(tok)
    assert "Classics" not in names


def test_tc073_a_person_cannot_delete_a_shelf_they_do_not_own() -> None:
    owner_tok = _signup("owner-alex.shelves.tc073@example.com")
    shelf_id = _create_shelf(owner_tok, "Travel")
    _add_book(owner_tok, shelf_id, "Lonely Planet Italy", "DK Eyewitness")

    intruder_tok = _signup("intruder-mia.shelves.tc073@example.com")

    response = client.delete(
        f"/shelves/{shelf_id}", headers={"Authorization": f"Bearer {intruder_tok}"}
    )

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"

    books_response = client.get(
        f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {owner_tok}"}
    )
    assert books_response.status_code == 200
    names = _shelf_names(owner_tok)
    assert "Travel" in names
    titles = [book["title"] for book in books_response.get_json()["books"]]
    assert "Lonely Planet Italy" in titles


def test_tc074_opening_a_deleted_shelfs_contents_returns_not_found() -> None:
    tok = _signup("luis.shelves.tc074@example.com")
    shelf_id = _create_shelf(tok, "Classics")
    _add_book(tok, shelf_id, "Dune", "Frank Herbert")
    _add_book(tok, shelf_id, "1984", "George Orwell")

    delete_response = client.delete(
        f"/shelves/{shelf_id}", headers={"Authorization": f"Bearer {tok}"}
    )
    assert delete_response.status_code == 204

    response = client.get(f"/shelves/{shelf_id}/books", headers={"Authorization": f"Bearer {tok}"})

    assert response.status_code == 404
    body = response.get_json()
    assert body["message"].lower() == "not found"


def test_tc029_create_another_shelf_when_many_already_exist() -> None:
    tok = _signup("bob.shelves.tc029@example.com")

    for i in range(1, 51):
        response = client.post(
            "/shelves",
            json={"name": f"Shelf-{i}"},
            headers={"Authorization": f"Bearer {tok}"},
        )
        assert response.status_code == 201

    response = client.post(
        "/shelves", json={"name": "Shelf-51"}, headers={"Authorization": f"Bearer {tok}"}
    )

    assert response.status_code == 201
    body = response.get_json()
    assert body["name"] == "Shelf-51"

    names = _shelf_names(tok)
    assert len(names) == 51
    assert "Shelf-51" in names

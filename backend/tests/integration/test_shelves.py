"""Integration tests for US-006 (create a shelf).

Covers AC-013 (creating a uniquely named shelf of 100 characters or fewer), AC-014
(duplicate shelf names are rejected), AC-015 (empty or over-long names are rejected) and
AC-016 (there is no cap on the number of shelves per person).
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

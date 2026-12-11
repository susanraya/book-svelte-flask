"""Integration tests for US-004 (signed-out visitors see only the sign-in page).

Covers AC-008 (a signed-out caller cannot reach protected shelf endpoints) and AC-009 /
NFR-003 (once a session has been ended, a protected action using that now-expired
token is refused and no protected content is returned).
"""

import secrets

from app import create_app

client = create_app().test_client()


def test_tc001_reading_shelves_without_a_session_is_refused() -> None:
    response = client.get("/shelves")

    assert response.status_code == 401
    assert not isinstance(response.get_json(), list)


def test_tc002_creating_a_shelf_without_a_session_is_refused() -> None:
    response = client.post("/shelves", json={"name": "Fantasy"})

    assert response.status_code == 401
    body = response.get_json()
    assert not isinstance(body, list)


def test_tc006_listing_shelves_with_an_expired_session_is_refused() -> None:
    email = "alice@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    tok = signup_response.get_json()["session_token"]

    logout_response = client.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"})
    assert logout_response.status_code == 200

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})

    assert shelves_response.status_code == 401
    assert not isinstance(shelves_response.get_json(), list)


def test_tc007_creating_a_shelf_with_an_expired_session_is_refused() -> None:
    email = "alice@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    tok = signup_response.get_json()["session_token"]

    logout_response = client.post("/auth/logout", headers={"Authorization": f"Bearer {tok}"})
    assert logout_response.status_code == 200

    shelf_response = client.post(
        "/shelves",
        json={"name": "Mystery Picks"},
        headers={"Authorization": f"Bearer {tok}"},
    )

    assert shelf_response.status_code == 401
    assert not isinstance(shelf_response.get_json(), list)

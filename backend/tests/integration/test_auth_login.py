"""Integration tests for POST /auth/login (US-002).

Covers AC-004 (successful sign-in starts a session and exposes the person's own
shelves) and AC-005 / NFR-004 (invalid credentials are refused with a generic
message that does not reveal whether the email is registered).
"""

import secrets

from app import create_app

client = create_app().test_client()


def _shelf_names(body: object) -> list[str]:
    """Pull the shelf names out of GET /shelves' body, whatever shape it is in.

    The openapi document does not pin down the success shape for this stub
    endpoint, so this reads either a bare list of names or a list of shelf
    objects that carry a "name" field.
    """
    assert isinstance(body, list)
    names = []
    for item in body:
        if isinstance(item, str):
            names.append(item)
        else:
            assert isinstance(item, dict)
            names.append(item["name"])
    return names


def test_tc015_successful_login_starts_a_session_and_exposes_the_persons_shelves() -> None:
    email = "alice@example.com"
    pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": pwd})
    assert signup_response.status_code == 201
    signup_tok = signup_response.get_json()["session_token"]

    for name in ("Sci-Fi", "Mystery"):
        shelf_response = client.post(
            "/shelves",
            json={"name": name},
            headers={"Authorization": f"Bearer {signup_tok}"},
        )
        assert shelf_response.status_code in (200, 201)

    login_response = client.post("/auth/login", json={"email": email, "password": pwd})

    assert login_response.status_code == 200
    login_body = login_response.get_json()
    assert "session_token" in login_body and login_body["session_token"]
    tok = login_body["session_token"]

    shelves_response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})

    assert shelves_response.status_code == 200
    names = _shelf_names(shelves_response.get_json())
    assert sorted(names) == ["Mystery", "Sci-Fi"]


def test_tc017_login_with_wrong_password_is_rejected_with_a_generic_message() -> None:
    email = "bob@example.com"
    correct_pwd = secrets.token_urlsafe(16)
    wrong_pwd = secrets.token_urlsafe(16)

    signup_response = client.post("/auth/signup", json={"email": email, "password": correct_pwd})
    assert signup_response.status_code == 201

    response = client.post("/auth/login", json={"email": email, "password": wrong_pwd})

    assert response.status_code >= 400
    body = response.get_json()
    assert body["message"].lower() == "invalid credentials"
    assert "session_token" not in body


def test_tc018_login_with_an_unregistered_email_gives_the_same_generic_message() -> None:
    unknown_pwd = secrets.token_urlsafe(16)

    reference_email = "bob2@example.com"
    reference_pwd = secrets.token_urlsafe(16)
    reference_wrong_pwd = secrets.token_urlsafe(16)
    signup_response = client.post(
        "/auth/signup", json={"email": reference_email, "password": reference_pwd}
    )
    assert signup_response.status_code == 201
    reference_response = client.post(
        "/auth/login", json={"email": reference_email, "password": reference_wrong_pwd}
    )

    response = client.post(
        "/auth/login", json={"email": "unknown@example.com", "password": unknown_pwd}
    )

    assert response.status_code == reference_response.status_code
    body = response.get_json()
    reference_body = reference_response.get_json()
    assert body["message"].lower() == "invalid credentials"
    assert body["message"] == reference_body["message"]
    assert "session_token" not in body

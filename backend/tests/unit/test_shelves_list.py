"""Unit tests for GET /shelves owner-scoped listing (AC-010)."""

import secrets

from sqlalchemy import select

from app import create_app
from app.auth.service import signup
from app.database import Base, SessionLocal, engine
from app.models import Shelf

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)

client = create_app().test_client()


def _signed_up_user(email: str) -> tuple[str, str]:
    """Create an account and return (user_id, session_token)."""
    pw = secrets.token_urlsafe(16)
    result = signup(email, pw)
    return result.user_id, result.session_token


def test_ac010_lists_only_shelves_the_signed_in_person_created():
    alice_id, alice_tok = _signed_up_user("alice.unit1@example.com")
    _bob_id, bob_tok = _signed_up_user("bob.unit1@example.com")

    client.post(
        "/shelves", json={"name": "Sci-Fi"}, headers={"Authorization": f"Bearer {alice_tok}"}
    )
    client.post(
        "/shelves", json={"name": "Fantasy"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )

    response = client.get("/shelves", headers={"Authorization": f"Bearer {alice_tok}"})

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.get_json()["shelves"]]
    assert names == ["Sci-Fi"]
    assert "Fantasy" not in names


def test_ac010_returns_an_empty_list_when_the_person_has_no_shelves():
    _user_id, tok = _signed_up_user("carol.unit1@example.com")

    response = client.get("/shelves", headers={"Authorization": f"Bearer {tok}"})

    assert response.status_code == 200
    assert response.get_json()["shelves"] == []


def test_ac010_newest_shelf_appears_first():
    _user_id, tok = _signed_up_user("dave.unit1@example.com")
    headers = {"Authorization": f"Bearer {tok}"}

    client.post("/shelves", json={"name": "Old Shelf"}, headers=headers)
    client.post("/shelves", json={"name": "New Shelf"}, headers=headers)

    response = client.get("/shelves", headers=headers)

    names = [shelf["name"] for shelf in response.get_json()["shelves"]]
    assert names[0] == "New Shelf"


def test_ac010_the_database_never_mixes_two_owners_shelves_in_one_query():
    alice_id, _alice_tok = _signed_up_user("alice.unit2@example.com")
    _bob_id, bob_tok = _signed_up_user("bob.unit2@example.com")

    client.post(
        "/shelves", json={"name": "Bob Only"}, headers={"Authorization": f"Bearer {bob_tok}"}
    )

    with SessionLocal() as db:
        shelves = db.scalars(select(Shelf).where(Shelf.user_id == alice_id)).all()
        assert shelves == []

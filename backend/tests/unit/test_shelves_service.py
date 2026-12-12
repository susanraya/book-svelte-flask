"""Unit tests for the shelves service: creation rules (AC-013, AC-014, AC-015, AC-016)."""

import secrets

from app.auth.service import signup
from app.database import Base, SessionLocal, engine
from app.shelves.service import ShelfError, create_shelf, list_shelves

# The unit test fixtures wrap `engine` in a transaction before any table exists;
# make sure the schema is there before that happens.
Base.metadata.create_all(bind=engine)


def _signed_up_user(email: str) -> str:
    """Create an account and return its user_id."""
    pw = secrets.token_urlsafe(16)
    return signup(email, pw).user_id


def test_ac013_creates_a_shelf_with_a_valid_name_and_it_appears_in_the_list():
    user_id = _signed_up_user("alice.service1@example.com")

    with SessionLocal() as db:
        created = create_shelf(db, user_id, "Fiction")

        assert created.name == "Fiction"
        names = [shelf.name for shelf in list_shelves(db, user_id)]
        assert names == ["Fiction"]


def test_ac013_accepts_a_name_of_exactly_100_characters():
    user_id = _signed_up_user("alice.service2@example.com")
    name = "A" * 100

    with SessionLocal() as db:
        created = create_shelf(db, user_id, name)
        assert created.name == name


def test_ac014_rejects_a_name_already_taken_by_the_same_person():
    user_id = _signed_up_user("alice.service3@example.com")

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")

        try:
            create_shelf(db, user_id, "Fiction")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "shelf_name_taken"

        names = [shelf.name for shelf in list_shelves(db, user_id)]
        assert names == ["Fiction"]


def test_ac014_the_same_name_is_allowed_for_a_different_person():
    alice_id = _signed_up_user("alice.service4@example.com")
    bob_id = _signed_up_user("bob.service4@example.com")

    with SessionLocal() as db:
        create_shelf(db, alice_id, "Fiction")
        created = create_shelf(db, bob_id, "Fiction")
        assert created.name == "Fiction"


def test_ac015_rejects_an_empty_name():
    user_id = _signed_up_user("alice.service5@example.com")

    with SessionLocal() as db:
        try:
            create_shelf(db, user_id, "")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "invalid_shelf_name"
        assert list_shelves(db, user_id) == []


def test_ac015_rejects_a_name_of_only_whitespace():
    user_id = _signed_up_user("alice.service6@example.com")

    with SessionLocal() as db:
        try:
            create_shelf(db, user_id, "   ")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "invalid_shelf_name"


def test_ac015_rejects_a_name_longer_than_100_characters():
    user_id = _signed_up_user("alice.service7@example.com")
    name = "B" * 101

    with SessionLocal() as db:
        try:
            create_shelf(db, user_id, name)
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "invalid_shelf_name"
        assert list_shelves(db, user_id) == []


def test_ac016_creating_a_shelf_when_many_already_exist_has_no_cap():
    user_id = _signed_up_user("bob.service8@example.com")

    with SessionLocal() as db:
        for i in range(1, 51):
            create_shelf(db, user_id, f"Shelf-{i}")

        created = create_shelf(db, user_id, "Shelf-51")

        assert created.name == "Shelf-51"
        assert len(list_shelves(db, user_id)) == 51

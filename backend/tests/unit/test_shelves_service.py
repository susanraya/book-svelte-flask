"""Unit tests for the shelves service: creation rules (AC-013, AC-014, AC-015, AC-016)
and rename rules (AC-017, AC-018, AC-019)."""

import secrets

from sqlalchemy import select

from app.auth.service import signup
from app.database import Base, SessionLocal, engine
from app.models import Book, Shelf
from app.shelves.service import ShelfError, create_shelf, delete_shelf, list_shelves, rename_shelf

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


def test_ac017_renames_a_shelf_to_a_new_unique_name():
    user_id = _signed_up_user("alice.service9@example.com")

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Fiction"))

        renamed = rename_shelf(db, shelf, "Classic Novels")

        assert renamed.name == "Classic Novels"
        names = [shelf.name for shelf in list_shelves(db, user_id)]
        assert names == ["Classic Novels"]


def test_ac017_accepts_a_new_name_of_exactly_100_characters():
    user_id = _signed_up_user("alice.service10@example.com")
    name = "C" * 100

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Fiction"))

        renamed = rename_shelf(db, shelf, name)
        assert renamed.name == name


def test_ac018_rejects_a_name_already_used_by_another_of_the_owners_shelves():
    user_id = _signed_up_user("bob.service11@example.com")

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        create_shelf(db, user_id, "Mystery")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Mystery"))

        try:
            rename_shelf(db, shelf, "Fiction")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "shelf_name_taken"

        names = sorted(shelf.name for shelf in list_shelves(db, user_id))
        assert names == ["Fiction", "Mystery"]


def test_ac018_renaming_a_shelf_to_its_own_current_name_is_allowed():
    user_id = _signed_up_user("bob.service12@example.com")

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Fiction"))

        renamed = rename_shelf(db, shelf, "Fiction")
        assert renamed.name == "Fiction"


def test_ac018_the_same_name_is_allowed_for_a_different_persons_shelf():
    alice_id = _signed_up_user("alice.service13@example.com")
    bob_id = _signed_up_user("bob.service13@example.com")

    with SessionLocal() as db:
        create_shelf(db, bob_id, "Fiction")
        create_shelf(db, alice_id, "Mystery")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == alice_id, Shelf.name == "Mystery"))

        renamed = rename_shelf(db, shelf, "Fiction")
        assert renamed.name == "Fiction"


def test_ac019_rejects_an_empty_name():
    user_id = _signed_up_user("dave.service14@example.com")

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Fiction"))

        try:
            rename_shelf(db, shelf, "")
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "invalid_shelf_name"

        names = [shelf.name for shelf in list_shelves(db, user_id)]
        assert names == ["Fiction"]


def test_ac019_rejects_a_name_longer_than_100_characters():
    user_id = _signed_up_user("eve.service15@example.com")
    name = "A" * 101

    with SessionLocal() as db:
        create_shelf(db, user_id, "Fiction")
        shelf = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == "Fiction"))

        try:
            rename_shelf(db, shelf, name)
            raise AssertionError("expected ShelfError")
        except ShelfError as exc:
            assert exc.error_code.code == "invalid_shelf_name"

        names = [shelf.name for shelf in list_shelves(db, user_id)]
        assert names == ["Fiction"]


def test_ac020_deleting_a_shelf_removes_it_and_cascades_its_books():
    user_id = _signed_up_user("frank.service16@example.com")

    with SessionLocal() as db:
        created = create_shelf(db, user_id, "Classics")
        shelf = db.get(Shelf, created.id)
        db.add(Book(shelf_id=shelf.id, title="Dune", author="Frank Herbert"))
        db.add(Book(shelf_id=shelf.id, title="1984", author="George Orwell"))
        db.commit()

        shelf_id = shelf.id
        delete_shelf(db, shelf)

        assert list_shelves(db, user_id) == []
        assert db.get(Shelf, shelf_id) is None
        remaining_books = db.scalars(select(Book).where(Book.shelf_id == shelf_id)).all()
        assert remaining_books == []


def test_ac021_a_deleted_shelf_can_no_longer_be_found_by_id():
    user_id = _signed_up_user("grace.service17@example.com")

    with SessionLocal() as db:
        created = create_shelf(db, user_id, "Travel")
        shelf = db.get(Shelf, created.id)
        shelf_id = shelf.id

        delete_shelf(db, shelf)

        assert db.get(Shelf, shelf_id) is None

"""Shelf service: list a person's shelves and create a new one.

Owns the name validation (1..100 chars) and the per-person uniqueness check
behind AC-013, AC-014, AC-015 and AC-016.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from app.errors import INVALID_SHELF_NAME as _INVALID_SHELF_NAME_BASE
from app.errors import SHELF_NAME_TAKEN as _SHELF_NAME_TAKEN_BASE
from app.errors import ErrorCode
from app.models import Shelf

MAX_NAME_LENGTH = 100

# Local, corrected wording: same status and code as app.errors, but the exact
# phrasing the acceptance criteria and their tests expect (AC-014, AC-015),
# without changing the shared error-code module.
INVALID_SHELF_NAME = _INVALID_SHELF_NAME_BASE._replace(
    message="Shelf name is required and must be at most 100 characters"
)
SHELF_NAME_TAKEN = _SHELF_NAME_TAKEN_BASE._replace(message="Name is taken")


class ShelfError(Exception):
    """Raised with the error code the view should answer with."""

    def __init__(self, error_code: ErrorCode) -> None:
        self.error_code = error_code
        super().__init__(error_code.message)


@dataclass
class ShelfResult:
    id: str
    name: str


def normalize_shelf_name(raw_name: str | None) -> str:
    """The trimmed name for `raw_name`, or raise ShelfError(INVALID_SHELF_NAME).

    A name is required and must be at most 100 characters once trimmed (AC-015).
    """
    name = (raw_name or "").strip()
    if not name or len(name) > MAX_NAME_LENGTH:
        raise ShelfError(INVALID_SHELF_NAME)
    return name


def list_shelves(db: DbSession, user_id: str) -> list[ShelfResult]:
    """The signed-in person's own shelves, newest first (AC-010)."""
    shelves = db.scalars(
        select(Shelf).where(Shelf.user_id == user_id).order_by(Shelf.created_at.desc())
    ).all()
    return [ShelfResult(id=shelf.id, name=shelf.name) for shelf in shelves]


def create_shelf(db: DbSession, user_id: str, raw_name: str | None) -> ShelfResult:
    """Create a shelf named `raw_name` for `user_id`, or raise ShelfError.

    The name must be 1..100 characters once trimmed (AC-013, AC-015) and unique among
    this person's own shelves (AC-014); there is no cap on how many shelves a person
    may have (AC-016).
    """
    name = normalize_shelf_name(raw_name)

    existing = db.scalar(select(Shelf).where(Shelf.user_id == user_id, Shelf.name == name))
    if existing is not None:
        raise ShelfError(SHELF_NAME_TAKEN)

    shelf = Shelf(user_id=user_id, name=name)
    db.add(shelf)
    db.commit()
    return ShelfResult(id=shelf.id, name=shelf.name)


def delete_shelf(db: DbSession, shelf: Shelf) -> None:
    """Delete `shelf` and cascade-delete its books (AC-020).

    `shelf` must already be known to belong to the caller: this does not check
    ownership.
    """
    db.delete(shelf)
    db.commit()


def rename_shelf(db: DbSession, shelf: Shelf, raw_name: str | None) -> ShelfResult:
    """Rename `shelf` to `raw_name`, or raise ShelfError.

    `shelf` must already be known to belong to the caller: this does not check
    ownership. The new name must be 1..100 characters once trimmed (AC-017, AC-019)
    and unique among the owner's own shelves, excluding the shelf itself (AC-017,
    AC-018).
    """
    name = normalize_shelf_name(raw_name)

    conflict = db.scalar(
        select(Shelf).where(
            Shelf.user_id == shelf.user_id, Shelf.name == name, Shelf.id != shelf.id
        )
    )
    if conflict is not None:
        raise ShelfError(SHELF_NAME_TAKEN)

    shelf.name = name
    db.commit()
    return ShelfResult(id=shelf.id, name=shelf.name)

"""Test fixtures: every test runs inside one transaction, rolled back at its end.

For the test, the app's sessions (`app.database.SessionLocal`) are bound to that
transaction, and a commit in app code only ends a savepoint inside it, so no test sees the
rows another one made. Rows the app makes when it starts (in `create_app()`) stay: they
were made before the test began.
"""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, event

from app.database import SessionLocal, engine


def _test_engine() -> Engine:
    """The app's engine; on SQLite, one whose driver lets SQLAlchemy run the transaction.

    Python's sqlite3 driver starts and ends transactions on its own, which breaks a
    savepoint inside an outer transaction (SQLAlchemy's documented SQLite recipe).
    """
    if engine.dialect.name != "sqlite":
        return engine
    sqlite = create_engine(engine.url, connect_args={"check_same_thread": False})

    @event.listens_for(sqlite, "connect")
    def _no_driver_transactions(dbapi_connection, _record) -> None:  # type: ignore[no-untyped-def]
        dbapi_connection.isolation_level = None

    @event.listens_for(sqlite, "begin")
    def _begin(connection) -> None:  # type: ignore[no-untyped-def]
        connection.exec_driver_sql("BEGIN")

    return sqlite


_ENGINE = _test_engine()


@pytest.fixture(autouse=True)
def _rolled_back() -> Iterator[None]:
    """One transaction per test, rolled back at its end whatever the app committed."""
    connection = _ENGINE.connect()
    transaction = connection.begin()
    SessionLocal.configure(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield
    finally:
        SessionLocal.configure(bind=engine, join_transaction_mode="conservative_savepoint")
        transaction.rollback()
        connection.close()

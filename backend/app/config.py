"""Server-wide configuration read once from the environment.

AC-032: MAX_BOOKS_PER_SHELF is a single server-configured value that applies to
every shelf alike; end users cannot override it per shelf (a shelf-creation
request that tries to set its own limit is ignored).
"""

import os


def _max_books_per_shelf() -> int:
    raw = os.getenv("MAX_BOOKS_PER_SHELF", "50")
    try:
        value = int(raw)
    except ValueError:
        return 50
    return value if value > 0 else 50


MAX_BOOKS_PER_SHELF = _max_books_per_shelf()

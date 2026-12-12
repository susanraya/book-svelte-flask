# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| GET | /health | health | `backend/app/__init__.py:34` | Liveness probe, and the only view here that is not a stub. |
| POST | /auth/login | post_auth_login | `backend/app/routes/api.py:129` | Sign in with email and password. Returns an opaque session token in the body. Invalid |
| POST | /auth/logout | post_auth_logout | `backend/app/routes/api.py:145` | End the current session by revoking the bearer token. |
| POST | /auth/signup | post_auth_signup | `backend/app/routes/api.py:113` | Create an account with email and password and start a session. Returns 'email already |
| DELETE | /books/{book_id} | delete_books_by_book_id | `backend/app/routes/api.py:364` | Delete a book from its shelf. Returns 'not found' if not owned (AC-012). |
| GET | /shelves | get_shelves | `backend/app/routes/api.py:156` | List the signed-in person's shelves (AC-010): only shelves they created, newest first. |
| POST | /shelves | post_shelves | `backend/app/routes/api.py:174` | Create a shelf with a name of 1..100 chars, unique per person. Returns 'name is taken' on |
| DELETE | /shelves/{shelf_id} | delete_shelves_by_shelf_id | `backend/app/routes/api.py:232` | Delete a shelf and cascade-delete its books. Returns 'not found' if not owned (AC-012). |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- GET /shelves/{shelf_id}/books
- PATCH /books/{book_id}
- PATCH /shelves/{shelf_id}
- POST /shelves/{shelf_id}/books
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `650ec3d`
<!-- sdlc:auto:end source -->

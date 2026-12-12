# Traceability Matrix

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start legend -->
Built from recorded links, not written by a model: requirement key → plan item (`source_stable_key`) → development ticket (`stable_key`) → the ticket's test steps → the last live deployment that started after the work finished. **AC tests** counts the story's acceptance criteria that have a test case, and those whose test cases all passed in the latest finished E2E run. **Tests** counts the tests written for the story, and **Result** how many last passed, how many failed and when, as of this page's generation; the Documentation tab shows them live.
<!-- sdlc:auto:end legend -->

<!-- sdlc:auto:start matrix -->
| Requirement | Epic | Title | Plan items | Sprint | Design | Code | Commits | Ticket | Test step | Tests | Result | AC tests | Deployed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | EPIC-001 | Sign up with email and password | US-001, US-001-T1, US-001-T2, US-001-T3, US-001-T4 | 1 | POST /auth/signup, api, db, spa, users | backend/app/__init__.py, backend/app/auth/__init__.py, backend/app/auth/service.py, backend/app/errors.py, backend/app/models.py +26 more | cda9c56 | delivered | succeeded | 0 | No tests | 0/3 tested · 0/3 passing | 650ec3d8bea8 |
| US-002 | EPIC-001 | Sign in to my account | US-002 | 1 | POST /auth/login, api, db, sessions, spa, users | backend/app/auth/service.py, backend/app/errors.py, backend/app/routes/api.py, backend/app/schemas.py, backend/tests/integration/test_auth_login.py +5 more | 70f32cd | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 650ec3d8bea8 |
| US-003 | EPIC-001 | Sign out of my account | US-003 | 1 | POST /auth/logout, api, sessions, spa | .env.example, README.md, backend/app/auth/service.py, backend/app/errors.py, backend/app/routes/api.py +9 more | a14f3e4 | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 650ec3d8bea8 |
| US-004 | EPIC-001 | Signed-out visitors see only the sign-in page | US-004 | 1 | api, sessions, spa | backend/tests/integration/test_us004_signed_out_access.py, frontend/src/lib/router.svelte.ts, frontend/src/lib/router.test.ts, frontend/src/screens/SignIn.svelte | 7a97c35 | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 650ec3d8bea8 |
| US-005 | EPIC-002 | See only my own shelves and books | US-005 | 1 | GET /shelves, GET /shelves/{shelf_id}/books, api, books, db, shelves | backend/app/errors.py, backend/app/models.py, backend/app/routes/api.py, backend/app/schemas.py, backend/tests/integration/test_shelf_privacy.py +8 more | 33910f8 | delivered | succeeded | 0 | No tests | 0/3 tested · 0/3 passing | 650ec3d8bea8 |
| US-006 | EPIC-003 | Create a shelf | US-006 | 1 | GET /shelves, POST /shelves, api, db, shelves, spa | backend/app/routes/api.py, backend/app/shelves/__init__.py, backend/app/shelves/service.py, backend/tests/integration/test_shelves.py, backend/tests/unit/test_shelves_service.py +2 more | 9daa660 | delivered | succeeded | 0 | No tests | 0/4 tested · 0/4 passing | 650ec3d8bea8 |
| US-007 | EPIC-003 | Rename a shelf | US-007 | 2 | PATCH /shelves/{shelf_id}, api, db, shelves | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-008 | EPIC-003 | Delete a shelf | US-008 | 2 | DELETE /shelves/{shelf_id}, api, books, db, shelves | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-009 | EPIC-004 | Add a book to a shelf | US-009 | 2 | POST /shelves/{shelf_id}/books, api, books, db, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-010 | EPIC-004 | View books on a shelf newest-first | US-010 | 2 | GET /shelves/{shelf_id}/books, api, books, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-011 | EPIC-004 | Toggle a book between read and not-read | US-011 | 2 | PATCH /books/{book_id}, api, books, db | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-012 | EPIC-004 | Edit a book's title and author | US-012 | 2 | PATCH /books/{book_id}, api, books, db, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-013 | EPIC-004 | Delete a book | US-013 | 2 | DELETE /books/{book_id}, api, books, db, spa | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
| US-014 | EPIC-005 | Enforce the per-shelf book limit | US-014 | 2 | POST /shelves/{shelf_id}/books, api, books, db, shelves | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
<!-- sdlc:auto:end matrix -->

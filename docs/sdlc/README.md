# book svelte flask — SDLC Documentation

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start overview -->
A personal bookshelf app.

A person can:
1. Sign up with an email and a password, sign in, and sign out. A signed-out person sees only the sign-in page.
2. Create shelves. A shelf has a name of at most 100 characters. One person cannot have two shelves with the same name; the app says the name is taken.
3. Add a book to one of their shelves, with a title and an author. Both are required.
4. See their shelves, and the books on one shelf, newest first, with the title, the author and whether it is read.
5. Mark a book as read, or as not read again.
6. Delete a book.

Each person sees and changes only their own shelves and books. Another person's shelf or book is not found.
A shelf holds at most a set number of books. The number is a setting, MAX_BOOKS_PER_SHELF, with a default of 50. When a shelf is full, the app says so.

There is no email, no payments and no file uploads. All data is stored in PostgreSQL.

**Documentation version:** v1
<!-- sdlc:auto:end overview -->

## Contents

<!-- sdlc:auto:start contents -->
| Document | State |
|---|---|
| [Requirements](requirements/README.md) | v1 approved |
| [Architecture](architecture/README.md) | 0 entries |
| [Planning](planning/README.md) | 5 entries |
| [Development](development/README.md) | 0 entries |
| [Testing](testing/README.md) | 0 entries |
| [Deployment](deployment/README.md) | 0 entries |
| [Maintenance](maintenance/README.md) | 0 entries |
| [Data model](architecture/data-model.md) | not generated yet |
| [API (OpenAPI)](architecture/api/openapi.yaml) | not generated yet |
| [Decisions (ADRs)](architecture/adr/README.md) | 0 decisions |
| [Sprint plan](development/sprint-plan.md) | not generated yet |
| [Developer guide](development/developer-guide.md) | not generated yet |
| [API reference](development/api-reference.md) | 0 routes |
| [Test report](testing/test-report.md) | not run yet |
| [Tests](testing/test-cases.md) | 0 tests |
| [Deployment guide](deployment/deployment-guide.md) | not deployed yet |
| [Runbook](deployment/runbook.md) | not deployed yet |
| [Release notes](deployment/release-notes.md) | 0 releases |
| [Traceability matrix](traceability-matrix.md) | 14 requirements |
| [Changelog](CHANGELOG.md) | 1 version |
<!-- sdlc:auto:end contents -->

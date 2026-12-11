# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-001 · approved · source: architecture:summary

Approved v1 architecture: Svelte 5 SPA + Flask 3.0 REST API + PostgreSQL 16, on AWS, with opaque bearer-token sessions.

Person signs up/in/out via email+password; login returns an opaque session token stored by the SPA and sent as Authorization: Bearer on every call; sign-out revokes it server-side. Per-person data isolation, shelf-name uniqueness, cascading shelf deletion, and the configurable per-shelf book limit are enforced in the backend and the database.

**Related:** US-001, US-002, US-003, US-004, US-005, US-006, US-007, US-008, US-009, US-010, US-011, US-012, US-013, US-014

### ARCH-COMP-SPA · approved · source: architecture:components:spa

Svelte 5 single-page app for sign-up/in/out and managing shelves and books.

Responsive SPA. Stores the opaque session token and sends it as Authorization: Bearer on every API call. Displays all validation, 'name is taken', 'shelf full' and 'not found' messages in-page.

### ARCH-COMP-API · approved · source: architecture:components:api

Flask 3.0 stateless REST API for auth, shelves and books.

Hashes passwords, issues and revokes opaque session tokens, enforces per-person data isolation, shelf-name uniqueness, name length, required fields, and the MAX_BOOKS_PER_SHELF limit.

### ARCH-COMP-DB · approved · source: architecture:components:db

PostgreSQL 16 durable store for users, sessions, shelves and books.

Enforces per-person unique shelf names, required columns, and cascading delete of books when a shelf is removed.

### ARCH-PATH-SIGNIN · approved · source: architecture:critical_paths:Sign in and establish session

Sign-in verifies password hash and issues an opaque bearer token stored client-side.

A registered person submits email and password. The API verifies the password hash, creates a server-side session row, and returns an opaque token in the body. The SPA stores it and sends it as a bearer token thereafter. Invalid credentials return a generic message without revealing whether the email exists.

**Related:** US-002, US-003, US-004

### ARCH-PATH-ADDBOOK · approved · source: architecture:critical_paths:Add a book with limit enforcement

Adding a book checks ownership, required fields, and the per-shelf book limit before insert.

The API resolves the session, confirms the shelf belongs to the caller (else 'not found'), validates required title and author, checks the current book count against MAX_BOOKS_PER_SHELF, and inserts the book as not-read.

**Related:** US-007, US-012, US-013

### ARCH-PATH-SHELFNAME · approved · source: architecture:critical_paths:Create or rename a shelf with uniqueness

Shelf create/rename validates name length and relies on a per-person unique constraint.

The API validates name length (1..100) and relies on a per-person unique database constraint; a conflict returns 'name is taken'.

**Related:** US-005, US-006, US-014

### ARCH-ENTITY-USERS · approved · source: architecture:entities:users

users table holds account identity and password hash.

Columns: id, email, password_hash, created_at.

**Related:** US-001, US-002, US-003, US-004

### ARCH-ENTITY-SESSIONS · approved · source: architecture:entities:sessions

sessions table backs the opaque bearer token mechanism.

Columns: token, user_id, created_at, expires_at.

**Related:** US-002, US-003

### ARCH-ENTITY-SHELVES · approved · source: architecture:entities:shelves

shelves table holds per-person shelves with unique names.

Columns: id, user_id, name, created_at. Per-person unique constraint on name enforced at the database level.

**Related:** US-005, US-006, US-012, US-013, US-014

### ARCH-ENTITY-BOOKS · approved · source: architecture:entities:books

books table holds books per shelf with read status.

Columns: id, shelf_id, title, author, is_read, created_at. Cascading delete (ON DELETE CASCADE) when the owning shelf is deleted.

**Related:** US-007, US-008, US-009, US-010, US-011, US-013

### ARCH-ENDPOINTS-AUTH · approved · source: architecture:endpoints:auth

Auth endpoints for signup, login and logout using opaque bearer tokens.

POST /auth/signup - create account + start session; 'email already registered' on duplicate, 'email and password are required' when missing. POST /auth/login - sign in, returns opaque token in body; invalid credentials return generic 'invalid credentials'. POST /auth/logout - revokes the bearer token.

**Related:** US-001, US-002, US-003, US-004

### ARCH-ENDPOINTS-SHELVES · approved · source: architecture:endpoints:shelves

Shelf endpoints for listing, creating, renaming, deleting shelves and listing/adding their books.

GET /shelves - list own shelves. POST /shelves - create (name 1..100 chars, unique per person; 'name is taken' on conflict). PATCH /shelves/{shelf_id} - rename under same rules; 'not found' if not owned. DELETE /shelves/{shelf_id} - delete + cascade-delete books; 'not found' if not owned. GET /shelves/{shelf_id}/books - list newest-first with title, author, read status; 'not found' if not owned. POST /shelves/{shelf_id}/books - add book as not-read; 'shelf full' at MAX_BOOKS_PER_SHELF, 'title and author are required' when missing, 'not found' if not owned.

**Related:** US-005, US-006, US-008, US-009, US-012, US-013, US-014

### ARCH-ENDPOINTS-BOOKS · approved · source: architecture:endpoints:books

Book endpoints for editing/toggling read status and deleting.

PATCH /books/{book_id} - edit title/author (both required) and/or toggle is_read; book stays on its shelf; 'not found' if not owned, 'title and author are required' when cleared. DELETE /books/{book_id} - delete from its shelf; 'not found' if not owned.

**Related:** US-010, US-011, US-012

### ARCH-DEPLOY-SPA · approved · source: architecture:deployment_nodes:Svelte Static Hosting

SPA served as static assets via S3 + CloudFront.

Svelte Static Hosting node: S3 + CloudFront acting as the static SPA origin, serving static assets.

### ARCH-DEPLOY-API · approved · source: architecture:deployment_nodes:Flask API Service

Flask API runs under gunicorn on AWS App Runner.

Flask API Service node: AWS App Runner running Flask 3.0 under gunicorn, in a Python 3.12 container.

### ARCH-DEPLOY-DB · approved · source: architecture:deployment_nodes:PostgreSQL Database

Managed PostgreSQL 16 via Amazon RDS.

PostgreSQL Database node: Amazon RDS for PostgreSQL 16.

### ARCH-TECH-FRONTEND · approved · source: architecture:technology_decisions:Frontend

Svelte 5 chosen as the frontend framework over React and Vue.

Built as an SPA storing the opaque session token and sending it as Authorization: Bearer, reading the API base URL from VITE_API_BASE_URL. Chosen for its small runtime, suiting a lightweight, personal-use, responsive app. Alternatives considered: React, Vue.

### ARCH-TECH-BACKEND · approved · source: architecture:technology_decisions:Backend

Flask 3.0 chosen as the backend framework over FastAPI and Django.

Serves a small stateless REST API for auth, shelves and books, enforcing ownership, uniqueness and the per-shelf limit. Runs under gunicorn as scaffolded. Alternatives considered: FastAPI, Django.

### ARCH-TECH-DB · approved · source: architecture:technology_decisions:Database

PostgreSQL 16 chosen as the database over MySQL and SQLite.

Enforces per-person unique shelf names via a composite unique constraint and cascading book deletion via ON DELETE CASCADE, so core rules hold at the data level even if app code has a bug. Alternatives considered: MySQL, SQLite.

### ARCH-TECH-CLOUD · approved · source: architecture:technology_decisions:Cloud

AWS chosen as the cloud provider over Fly.io and Render.

Managed RDS PostgreSQL removes manual patching and backups; static hosting via S3/CloudFront serves the Svelte SPA; App Runner runs the Flask API. Scales down to low cost for personal use. Alternatives considered: Fly.io, Render.
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| spa | Svelte Web App | Svelte 5 | Responsive single-page UI for sign-up/sign-in/sign-out, shelves and books. Stores the opaque session token and sends it as Authorization: Bearer on every API call. Shows all validation, 'name is taken', 'shelf full' and 'not found' messages in-page. | api |
| api | Flask REST API | Flask 3.0 | Stateless HTTP API exposing auth, shelf and book endpoints. Hashes passwords, issues and revokes opaque session tokens, enforces per-person data isolation, name uniqueness, name length, required fields, and the MAX_BOOKS_PER_SHELF limit. | db |
| db | PostgreSQL Database | PostgreSQL 16 | Durable storage of users, sessions, shelves and books. Enforces per-person unique shelf names, required columns, and cascading delete of books when a shelf is removed. | — |

```mermaid
graph TD
  c_spa["Svelte Web App"]
  c_api["Flask REST API"]
  c_db["PostgreSQL Database"]
  c_spa --> c_api
  c_api --> c_db
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Sign in and establish session

A registered person submits email and password. The API verifies the password hash, creates a server-side session row, and returns an opaque token in the body. The SPA stores it and sends it as a bearer token thereafter. Invalid credentials return a generic message without revealing whether the email exists.

- **Components:** spa, api, db
- **Modules:** auth_routes, auth_service, session_store, user_repository
- **Key functions:** login(email, password), verify_password(password, password_hash), create_session(user_id), revoke_session(token)

```mermaid
sequenceDiagram
  participant U as Svelte App
  participant A as Flask API
  participant D as PostgreSQL
  U->>A: POST /auth/login email, password
  A->>D: SELECT user by email
  D-->>A: user row or none
  A->>A: verify_password hash
  A->>D: INSERT session token for user
  D-->>A: session stored
  A-->>U: 200 token in body
  U->>U: store token in memory-local storage
  U->>A: GET /shelves Authorization Bearer token
```

### Add a book with limit enforcement

A signed-in person adds a book to one of their shelves. The API resolves the session, confirms the shelf belongs to the caller (else 'not found'), validates required title and author, checks the current book count against MAX_BOOKS_PER_SHELF, and inserts the book as not-read.

- **Components:** spa, api, db
- **Modules:** book_routes, auth_middleware, shelf_repository, book_service, config
- **Key functions:** require_session(authorization_header), get_owned_shelf(user_id, shelf_id), count_books(shelf_id), add_book(shelf_id, title, author)

```mermaid
sequenceDiagram
  participant U as Svelte App
  participant A as Flask API
  participant D as PostgreSQL
  U->>A: POST /shelves/id/books Bearer token, title, author
  A->>D: SELECT session by token
  D-->>A: user_id
  A->>D: SELECT shelf where id and owner equals user_id
  D-->>A: shelf or none
  A->>A: if none return 404 not found
  A->>A: validate title and author present
  A->>D: SELECT count books for shelf
  D-->>A: count
  A->>A: if count >= MAX_BOOKS_PER_SHELF return shelf full
  A->>D: INSERT book read false
  D-->>A: book row
  A-->>U: 201 book
```

### Create or rename a shelf with uniqueness

A signed-in person creates or renames a shelf. The API validates name length (1..100) and relies on a per-person unique constraint; a conflict returns 'name is taken'.

- **Components:** spa, api, db
- **Modules:** shelf_routes, auth_middleware, shelf_service, shelf_repository
- **Key functions:** validate_name(name), create_shelf(user_id, name), rename_shelf(user_id, shelf_id, name)

```mermaid
sequenceDiagram
  participant U as Svelte App
  participant A as Flask API
  participant D as PostgreSQL
  U->>A: POST /shelves Bearer token, name
  A->>D: SELECT session by token
  D-->>A: user_id
  A->>A: validate name length 1 to 100
  A->>D: INSERT shelf owner user_id name
  D-->>A: unique violation or row
  A->>A: on violation return name is taken
  A-->>U: 201 shelf or 409 message
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Svelte Static Hosting | S3 + CloudFront (static SPA origin) | Static assets | CDN edge, no servers | dev |
| Flask API Service | AWS App Runner (Flask 3.0 under gunicorn) | Python 3.12 container | Single small instance, scale-to-few | dev |
| PostgreSQL Database | Amazon RDS for PostgreSQL 16 | PostgreSQL 16 | Single small instance with automated backups | dev |

| Source | Target | Protocol |
|---|---|---|
| Svelte Static Hosting | Flask API Service | HTTPS |
| Flask API Service | PostgreSQL Database | TLS (PostgreSQL wire protocol) |

```mermaid
graph LR
  n_Svelte_Static_Hosting["Svelte Static Hosting<br/>S3 + CloudFront (static SPA origin)"]
  n_Flask_API_Service["Flask API Service<br/>AWS App Runner (Flask 3.0 under gunicorn)"]
  n_PostgreSQL_Database["PostgreSQL Database<br/>Amazon RDS for PostgreSQL 16"]
  n_Svelte_Static_Hosting -->|"HTTPS"| n_Flask_API_Service
  n_Flask_API_Service -->|"TLS (PostgreSQL wire protocol)"| n_PostgreSQL_Database
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | Svelte 5 | [ADR-0001](adr/frontend.md) |
| Backend | Flask 3.0 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->

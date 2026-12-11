<!-- sdlc:auto:start adr -->
# ADR-0002: Use Flask 3.0 for Backend

Status: Accepted  
Date: 2026-12-11

## Context and Problem Statement

Which Backend technology does the project use? Decided in architecture v1.

## Considered Options

- Flask 3.0
- FastAPI
- Django

## Decision Outcome

Chosen option: Flask 3.0, because The approved backend. Serves a small stateless REST API for auth, shelves and books, enforcing ownership, uniqueness and the per-shelf limit. Runs under gunicorn as scaffolded.

## Consequences

Flask is unopinionated, so auth, sessions and validation are assembled from libraries rather than built in; acceptable for this small surface.
<!-- sdlc:auto:end adr -->
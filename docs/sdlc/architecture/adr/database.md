<!-- sdlc:auto:start adr -->
# ADR-0003: Use PostgreSQL 16 for Database

Status: Accepted  
Date: 2026-12-11

## Context and Problem Statement

Which Database technology does the project use? Decided in architecture v1.

## Considered Options

- PostgreSQL 16
- MySQL
- SQLite

## Decision Outcome

Chosen option: PostgreSQL 16, because The approved database. Enforces per-person unique shelf names via a composite unique constraint and cascading book deletion via ON DELETE CASCADE, so core rules hold at the data level even if app code has a bug.

## Consequences

Heavier than SQLite for a personal app, but managed hosting on RDS removes the operational burden.
<!-- sdlc:auto:end adr -->
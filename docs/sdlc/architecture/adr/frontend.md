<!-- sdlc:auto:start adr -->
# ADR-0001: Use Svelte 5 for Frontend

Status: Accepted  
Date: 2026-12-11

## Context and Problem Statement

Which Frontend technology does the project use? Decided in architecture v1.

## Considered Options

- Svelte 5
- React
- Vue

## Decision Outcome

Chosen option: Svelte 5, because The approved frontend. Built as a single-page app that stores the opaque session token and sends it as Authorization: Bearer, reading the API base URL from VITE_API_BASE_URL. Its small runtime suits a lightweight personal-use, responsive app.

## Consequences

Smaller ecosystem than React, but the UI is simple (forms and lists) so this is not a constraint here.
<!-- sdlc:auto:end adr -->
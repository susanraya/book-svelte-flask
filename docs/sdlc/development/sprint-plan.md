# Sprint Plan

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start sprints -->
## Sprint 1: Sprint 1

Stand up authentication: sign-up, sign-in and sign-out with server-side sessions and hashed passwords

Capacity: 20 points · Committed: 16

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-001 | Story | Sign up with email and password | 8 | backend-agent | — |
| ↳ US-001-T1 | Task | Add users table migration with hashed-password column | — | backend-agent | — |
| ↳ US-001-T2 | Task | Implement POST /auth/signup endpoint | — | backend-agent | — |
| ↳ US-001-T3 | Task | Wire server-side session creation on successful signup | — | backend-agent | — |
| ↳ US-001-T4 | Task | Build sign-up form UI with in-page validation messages | — | frontend-agent | — |
| US-002 | Story | Sign in to my account | 5 | backend-agent | US-001 |
| US-003 | Story | Sign out of my account | 3 | backend-agent | US-002 |

## Sprint 2: Sprint 2

Lock down access for signed-out visitors and other people's data, and let people create and rename shelves

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-004 | Story | Signed-out visitors see only the sign-in page | 5 | frontend-agent | US-002, US-003 |
| US-005 | Story | See only my own shelves and books | 5 | backend-agent | US-002 |
| US-006 | Story | Create a shelf | 5 | backend-agent | US-002 |
| US-007 | Story | Rename a shelf | 3 | backend-agent | US-006 |

## Sprint 3: Sprint 3

Deliver the full book workflow on a shelf -- add, view, toggle, edit -- plus shelf deletion and the per-shelf book limit

Capacity: 20 points · Committed: 19

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-008 | Story | Delete a shelf | 3 | backend-agent | US-006 |
| US-009 | Story | Add a book to a shelf | 5 | backend-agent | US-006 |
| US-010 | Story | View books on a shelf newest-first | 3 | frontend-agent | US-009 |
| US-011 | Story | Toggle a book between read and not-read | 2 | backend-agent | US-009 |
| US-012 | Story | Edit a book's title and author | 3 | backend-agent | US-009 |
| US-014 | Story | Enforce the per-shelf book limit | 3 | backend-agent | US-009 |

## Sprint 4: Sprint 4

Finish remaining book management with delete-a-book

Capacity: 20 points · Committed: 2

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-013 | Story | Delete a book | 2 | backend-agent | US-009 |

## Unscheduled

_Nothing unscheduled._
<!-- sdlc:auto:end sprints -->

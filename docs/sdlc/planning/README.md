# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

People create an account with email and password, sign in, and sign out, with passwords hashed and sessions managed server-side.

Signed-out visitors can only reach the sign-in page; signing out ends the session. No email, notifications, or third-party integrations are involved. Assumption stated in input: auth is email/password with securely hashed passwords and server-side sessions, no third-party integrations.

**Related:** US-001, US-002, US-003, US-004

### EPIC-002 · approved · source: planning:EPIC-002

Each signed-in person sees and changes only their own shelves and books; another person's data is treated as not found.

Applies to every shelf and book operation (view, edit, delete, add).

**Related:** US-005

### EPIC-003 · approved · source: planning:EPIC-003

A person can create, rename, and delete shelves; shelf names are limited to 100 characters and must be unique per person.

A duplicate name returns 'name is taken'. Deleting a shelf removes the books on it. No cap on the number of shelves a person may create (assumption stated in input). All errors are surfaced as in-page messages.

**Related:** US-006, US-007, US-008

### EPIC-004 · approved · source: planning:EPIC-004

Within a shelf, a person can add, view, edit, delete, and toggle the read status of books; title and author are required.

Books are shown newest-first with title, author, and read status. Books stay on their original shelf and are not moved between shelves (assumption stated in input). Title and author remain required on edit as well as add.

**Related:** US-009, US-010, US-011, US-012, US-013

### EPIC-005 · approved · source: planning:EPIC-005

Each shelf holds at most MAX_BOOKS_PER_SHELF books, a server-side config value defaulting to 50.

Applied uniformly to every shelf; not editable per-shelf by end users (assumption stated in input). Adding to a full shelf is refused with an in-page 'shelf full' message.

**Related:** US-014

### PLAN-SPRINT-1 · approved · source: planning:Sprint 1

Sprint 1 stands up authentication: sign-up, sign-in, and sign-out with server-side sessions and hashed passwords.

Goal: 'Stand up authentication: sign-up, sign-in and sign-out with server-side sessions and hashed passwords'. Capacity: 30 points. Plan version 1, approved. Task breakdown given for US-001: users table migration with hashed-password column, POST /auth/signup endpoint, server-side session creation on signup, sign-up form UI with in-page validation messages. The input does not explicitly state which stories besides those under EPIC-001 are assigned to this sprint.

**Related:** EPIC-001, US-001, US-002, US-003, US-004

### PLAN-SPRINT-2 · approved · source: planning:Sprint 2

Sprint 2 locks down access for signed-out visitors and other people's data, and adds shelf creation and renaming.

Goal: 'Lock down access for signed-out visitors and other people's data, and let people create and rename shelves'. Capacity: 30 points. Plan version 1, approved. The input does not explicitly map individual items to this sprint beyond the goal text; no task breakdown was provided for Sprint 2.

**Related:** EPIC-002, EPIC-003, US-005, US-006, US-007
<!-- sdlc:auto:end narrative -->

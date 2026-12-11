# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

People create an account with email and password, sign in, and sign out, with hashed passwords and server-side sessions. Signed-out visitors can only reach the sign-in page.

Assumption stated in input: auth is email/password with securely hashed passwords and server-side sessions; no third-party integrations, no email, no notifications.

**Related:** US-001, US-002, US-003, US-004

### EPIC-002 · approved · source: planning:EPIC-002

Each signed-in person sees and changes only their own shelves and books; another person's data is treated as 'not found' across every shelf/book operation.

**Related:** US-005

### EPIC-003 · approved · source: planning:EPIC-003

A person can create, rename, and delete shelves, with a 100-character name limit that must be unique per person; deleting a shelf removes its books.

Assumption stated in input: no cap on the number of shelves a person may create. All errors are surfaced as in-page messages.

**Related:** US-006, US-007, US-008

### EPIC-004 · approved · source: planning:EPIC-004

Within a shelf, a person can add, view (newest-first), toggle read status, edit, and delete books. Title and author stay required; books do not move between shelves.

Assumption stated in input: books are not moved between shelves.

**Related:** US-009, US-010, US-011, US-012, US-013

### EPIC-005 · approved · source: planning:EPIC-005

Each shelf holds at most MAX_BOOKS_PER_SHELF books, a server-side configuration defaulting to 50 and applied uniformly; adding to a full shelf shows 'shelf full'.

Assumption stated in input: the limit is not editable per-shelf by end users.

**Related:** US-014
<!-- sdlc:auto:end narrative -->

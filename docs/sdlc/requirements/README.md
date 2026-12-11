# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-TECH-001 · approved · source: requirements:technology stack

Technology stack approved by the product owner: Flask backend, Svelte frontend, PostgreSQL database, hosted on AWS.

Backend: Flask 3.0. Frontend: Svelte 5. Database: PostgreSQL 16 — chosen because the data (people, shelves, books) is a tidy relational set with strict rules (unique shelf names per person, cascading delete of books when a shelf is deleted); PostgreSQL enforces these at the data level even if application code has bugs. Cloud: AWS — provides managed, always-on hosting and managed PostgreSQL so the server does not need manual patching/backups, and can scale down for low-cost personal use or up later without migration. Stack is to be designed against exactly as specified, no substitutions.

### REQ-SVC-001 · approved · source: requirements:scope

No third-party services are used. There is no email/notification service, no payment service, and no file-upload/storage service.

Explicitly out of scope: email, payments, file uploads. All data is stored in PostgreSQL only. No email or SMS notifications of any kind are sent; all messages are shown in-page (ties to NFR-005).

### REQ-SCOPE-001 · approved · source: requirements:scope

Defines what the lightweight-delivery app covers: account auth, private per-person shelves/books, and basic CRUD with a per-shelf book cap. Free to use, no billing.

In scope: email/password sign-up, sign-in, sign-out; sign-in page as the only view for signed-out visitors; private per-person data (others' shelves/books return 'not found'); create shelf (name ≤100 chars, unique per person, 'name is taken' on duplicate); add book to shelf with required title and author; view a shelf's books newest-first with title, author, read status; toggle read/not-read; edit a book's title and author; delete a book; rename a shelf under the same uniqueness/length rules; delete a shelf (removes its books); per-shelf book limit with 'shelf full' message when reached; server-configured book limit per shelf, default 50, applied to every shelf; no cap on number of shelves per person; all limits/errors shown in-page only. Out of scope: email, payments, file uploads, any notifications. Free to use with no billing.

### REQ-FUNC-SIGNIN · approved · source: requirements:Sign-in & accounts

Covers account creation, sign-in, sign-out, and restricting signed-out visitors to only the sign-in/sign-up pages.

Sign up with email and password: creates account and signs the person in; missing email or password shows 'both are required'; existing email shows 'email is already registered'. Sign in: registered person signs in with email/password to reach their own shelves/books; non-matching credentials show 'invalid credentials'. Sign out: ends the session and returns to the sign-in page so no one sharing the browser can reach the account. Restrict signed-out visitors: unauthenticated visitors can reach only sign-in and sign-up pages; any other requested page shows the sign-in page instead.

### REQ-FUNC-SHELVES · approved · source: requirements:My shelves

Covers creating, renaming, and deleting shelves, with name length/uniqueness rules and no cap on shelf count.

Create a shelf: name required, ≤100 characters, unique among the person's own shelves; duplicate shows 'name is taken'; empty/too-long name shows a required-and-length message; no limit on number of shelves per person. Rename a shelf: same length/uniqueness rules; duplicate shows 'name is taken', invalid name shows the required-and-length message and leaves the name unchanged. Delete a shelf: removes the shelf and all its books; opening the deleted shelf afterward returns 'not found'.

### REQ-FUNC-BOOKS · approved · source: requirements:Books on a shelf

Covers adding, viewing, toggling read status, editing, and deleting books, plus the per-shelf book limit.

Add a book: requires title and author; starts as not-read; missing either field shows 'both are required' and the book is not added. View books newest-first: shelf lists its books newest-first with title, author, and read status; an empty shelf shows an empty list with no error. Toggle read status: switches a book between read and not-read. Edit a book: title and author remain required after adding; clearing either stops the save and shows the required message; the book stays on the same shelf. Delete a book: removes it from the shelf's list. Per-shelf book limit: server-configured value, default 50, applied the same way to every shelf, not changeable per-shelf by users; adding to a full shelf is refused with 'shelf full'; deleting a book frees space for a new addition.

### NFR-001 · approved · source: requirements:NFR-001

Each person's shelves and books are private; requests touching another person's data are refused and return 'not found'.

Category: privacy. Any view, edit, delete, or add operation targeting a shelf or book belonging to someone else is refused and returns 'not found' rather than an access-denied message.

### NFR-002 · approved · source: requirements:NFR-002

Passwords are stored only in hashed form, never as plain text.

Category: security. Account passwords must be hashed before storage; plain-text password storage is disallowed.

### NFR-003 · approved · source: requirements:NFR-003

Access to shelves/books requires a server-side session; sign-out and session expiry both return the person to the sign-in page.

Category: security. Signing out ends the session and returns to sign-in. Signed-out visitors can reach only sign-in/sign-up pages. When a session has expired, any protected action is refused and the person is returned to the sign-in page.

### NFR-004 · approved · source: requirements:NFR-004

Failed sign-in attempts show a generic 'invalid credentials' message that does not reveal whether the email is registered.

Category: privacy. Protects against account-enumeration by keeping the failure message identical regardless of whether the email exists.

### NFR-005 · approved · source: requirements:NFR-005

All validation and limit messages (e.g., 'name is taken', 'shelf full', 'not found') are shown in-page only; no email, SMS, or other notifications are sent.

Category: usability. The app has no notification channel of any kind; every message surfaces directly in the UI.

### NFR-006 · approved · source: requirements:NFR-006

Delivered as a responsive web application that works across common screen sizes.

Category: compatibility. No specific breakpoints or devices are enumerated in the input beyond 'common screen sizes'.

### NFR-007 · approved · source: requirements:NFR-007

Accepted risk: this is a low-scale personal-use app; no high-concurrency, throughput, or response-time targets are set or guaranteed.

Category: performance (accepted risk). Explicitly no performance targets were set for this personal-use scale, and none are guaranteed.
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v1  
**Delivery scope:** lightweight  
**Approved:** 2026-12-11

**Capabilities in scope:** Email and password sign-up, sign-in and sign-out, Sign-in page as the only view for signed-out visitors, Private per-person data; others' shelves and books return "not found", Create a shelf, name ≤100 chars, unique per person ("name is taken"), Add a book to a shelf with a required title and author, View a shelf's books newest-first with title, author and read status, Toggle a book between read and not-read, Edit a book's title and author, Delete a book, Rename a shelf under the same uniqueness and length rules, Delete a shelf, removing the books on it, Per-shelf book limit with a "shelf full" message when reached, In-page error and limit messages for all validation, Server-configured book limit per shelf, default 50, applied to every shelf, No cap on how many shelves a person can create, Title and author editable after adding; books stay on their shelf, Free to use, with no billing, Limits and errors shown only in-page, with no email or notifications

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | Flask | — |
| cloud | AWS | A small, always-on web app with a PostgreSQL database needs a reliable place to run and store data, and AWS covers both with managed database hosting so you are not patching or backing up the server by hand. It scales down to low cost for a personal-use app and up later if you ever open it to more people, so you won't need to move. |
| database | PostgreSQL | This is the database you confirmed, and it fits: your data is a tidy set of related records — people, their shelves, and the books on each shelf — with strict rules like unique shelf names per person and cascading deletes (removing a shelf removes its books). PostgreSQL enforces those relationships and uniqueness rules reliably at the data level, so the limits hold even if the app code has a bug. |
| frontend | Svelte | — |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Account Access and Authentication

People create an account with email and password, sign in, and sign out. Passwords are stored only in hashed form and sessions are managed server-side. A signed-out visitor can only reach the sign-in page. Signing out ends the session. No email, notifications, or third-party integrations are involved (assumption: auth is email/password with securely hashed passwords and server-side sessions; no third-party integrations).

### US-001: Sign up with email and password

**Priority:** critical

> As a new visitor, I want to create an account using my email address and a password, so that I can start managing my own private bookshelf.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | I am on the sign-up form and no account exists for my email | I submit a valid email and a password | my account is created, my password is stored only in hashed form, and I am signed in |
| AC-002 | I am on the sign-up form | I submit without providing an email or without providing a password | the account is not created and an in-page message tells me email and password are required |
| AC-003 | an account already exists for the email I enter | I submit the sign-up form with that email | no new account is created and an in-page message tells me the email is already registered |

### US-002: Sign in to my account

**Priority:** critical

> As a registered person, I want to sign in with my email and password, so that I can access my shelves and books.

| ID | Given | When | Then |
|---|---|---|---|
| AC-004 | I have an account | I submit my correct email and password | a server-side session is started and I see my own shelves |
| AC-005 | I am on the sign-in page | I submit an email and password that do not match any account | I am not signed in and an in-page message tells me the credentials are invalid, without revealing whether the email exists |

### US-003: Sign out of my account

**Priority:** high

> As a signed-in person, I want to sign out, so that my session ends and no one using this browser can reach my shelves.

| ID | Given | When | Then |
|---|---|---|---|
| AC-006 | I am signed in | I sign out | my session is ended and I am returned to the sign-in page |
| AC-007 | I have signed out | I try to open a shelf or book page | I am shown only the sign-in page and not the protected content |

### US-004: Signed-out visitors see only the sign-in page

**Priority:** critical

> As a signed-out visitor, I want to be limited to the sign-in page until I authenticate, so that no one can view private data without signing in.

| ID | Given | When | Then |
|---|---|---|---|
| AC-008 | I am not signed in | I request any application page other than sign-in or sign-up | I am shown the sign-in page instead of the requested content |
| AC-009 | my session has expired | I attempt an action that requires being signed in | the action is refused and I am returned to the sign-in page |

## EPIC-002: Private Per-Person Data Isolation

Each signed-in person sees and changes only their own shelves and books. Another person's shelf or book is treated as not found. This applies to every shelf and book operation.

### US-005: See only my own shelves and books

**Priority:** critical

> As a signed-in person, I want to see and manage only my own shelves and books, so that my collection stays private to me.

| ID | Given | When | Then |
|---|---|---|---|
| AC-010 | I am signed in | I view my shelves | I see only shelves I created and none belonging to any other person |
| AC-011 | I am signed in | I request a shelf or book that belongs to another person | the app returns "not found" |
| AC-012 | I am signed in | I attempt to edit, delete, or add to a shelf or book that belongs to another person | the action is refused and the app returns "not found" |

## EPIC-003: Shelf Management

A person can create, rename, and delete shelves. A shelf name is at most 100 characters and must be unique per person; a duplicate returns "name is taken". Deleting a shelf removes the books on it. There is no cap on the number of shelves a person may create (assumption). All errors are surfaced as in-page messages.

### US-006: Create a shelf

**Priority:** critical

> As a signed-in person, I want to create a shelf with a name, so that I can organise my books into collections.

| ID | Given | When | Then |
|---|---|---|---|
| AC-013 | I am signed in and have no shelf named "Fiction" | I create a shelf named "Fiction" with a name of 100 characters or fewer | the shelf is created and appears in my list of shelves |
| AC-014 | I already have a shelf with a given name | I try to create another shelf with the same name | the shelf is not created and an in-page message says "name is taken" |
| AC-015 | I am creating a shelf | I submit an empty name or a name longer than 100 characters | the shelf is not created and an in-page message states the name is required and must be at most 100 characters |
| AC-016 | I already have any number of shelves | I create another uniquely named shelf | it is created, because there is no cap on the number of shelves per person |

### US-007: Rename a shelf

**Priority:** high

> As a signed-in person, I want to rename one of my shelves, so that I can keep shelf names meaningful over time.

| ID | Given | When | Then |
|---|---|---|---|
| AC-017 | I own a shelf and have no other shelf with the target name | I rename it to a new name of 100 characters or fewer | the shelf's name is updated |
| AC-018 | I own a shelf and already have another shelf with the target name | I try to rename the shelf to that name | the name is not changed and an in-page message says "name is taken" |
| AC-019 | I am renaming a shelf | I submit an empty name or a name longer than 100 characters | the name is not changed and an in-page message states the name is required and must be at most 100 characters |

### US-008: Delete a shelf

**Priority:** high

> As a signed-in person, I want to delete one of my shelves, so that I can remove collections I no longer want.

| ID | Given | When | Then |
|---|---|---|---|
| AC-020 | I own a shelf that holds books | I delete the shelf | the shelf and all books on it are removed from my collection |
| AC-021 | the shelf I deleted no longer exists | I try to open it | the app returns "not found" |

## EPIC-004: Book Management

Within one of their shelves, a person can add a book with a required title and author, view the shelf's books newest-first showing title, author and read status, toggle a book between read and not-read, edit a book's title and author, and delete a book. Books stay on their original shelf and are not moved between shelves (assumption). Both title and author remain required when editing.

### US-009: Add a book to a shelf

**Priority:** critical

> As a signed-in person, I want to add a book with a title and author to one of my shelves, so that I can record the books in that collection.

| ID | Given | When | Then |
|---|---|---|---|
| AC-022 | I own a shelf that is not full | I add a book with a title and an author | the book is added to that shelf with a read status of not-read |
| AC-023 | I am adding a book | I submit without a title or without an author | the book is not added and an in-page message states that title and author are required |

### US-010: View books on a shelf newest-first

**Priority:** high

> As a signed-in person, I want to view the books on a shelf newest-first with their title, author and read status, so that I can review what is in that collection.

| ID | Given | When | Then |
|---|---|---|---|
| AC-024 | I own a shelf containing several books added at different times | I open the shelf | its books are listed newest-first, each showing title, author and read status |
| AC-025 | I own a shelf that has no books | I open the shelf | I see the shelf with an empty book list and no error |

### US-011: Toggle a book between read and not-read

**Priority:** medium

> As a signed-in person, I want to mark a book as read or not-read, so that I can track which books I have finished.

| ID | Given | When | Then |
|---|---|---|---|
| AC-026 | I own a book currently marked not-read | I toggle its read status | it becomes marked as read |
| AC-027 | I own a book currently marked read | I toggle its read status | it becomes marked as not-read |

### US-012: Edit a book's title and author

**Priority:** medium

> As a signed-in person, I want to edit the title and author of a book after adding it, so that I can correct or update its details.

| ID | Given | When | Then |
|---|---|---|---|
| AC-028 | I own a book | I change its title and author to non-empty values and save | the book keeps its place on the same shelf and shows the updated title and author (assumption: books are not moved between shelves) |
| AC-029 | I am editing a book | I clear the title or the author and try to save | the change is not saved and an in-page message states that title and author are required |

### US-013: Delete a book

**Priority:** medium

> As a signed-in person, I want to delete a book from a shelf, so that I can remove books I no longer want to track.

| ID | Given | When | Then |
|---|---|---|---|
| AC-030 | I own a book on one of my shelves | I delete it | the book is removed from the shelf and no longer appears in the list |

## EPIC-005: Per-Shelf Book Limit and Configuration

Each shelf holds at most MAX_BOOKS_PER_SHELF books. This is a server-side configuration value with a default of 50, applied to every shelf and not editable per-shelf by end users (assumption). When a shelf is full, adding another book is refused with an in-page "shelf full" message.

### US-014: Enforce the per-shelf book limit

**Priority:** high

> As a signed-in person, I want to be told when a shelf is full so I cannot exceed the configured limit, so that I understand why I cannot add more books to that shelf.

| ID | Given | When | Then |
|---|---|---|---|
| AC-031 | a shelf of mine already holds MAX_BOOKS_PER_SHELF books | I try to add another book to it | the book is not added and an in-page message says the shelf is full |
| AC-032 | the server configuration sets MAX_BOOKS_PER_SHELF and it defaults to 50 when not overridden | the limit is checked for any shelf | the same configured value applies to every shelf and cannot be changed per-shelf by end users |
| AC-033 | a full shelf from which I have deleted a book so it is below the limit | I add a new book | the book is added successfully |
<!-- sdlc:auto:end epics -->

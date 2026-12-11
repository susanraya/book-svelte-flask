# Data Model

<!-- sdlc:auto:start entities -->
### users

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| email | citext | False | — | False |
| password_hash | text | False | — | False |
| created_at | timestamptz | False | — | False |

### sessions

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| token | text | True | — | False |
| user_id | uuid | False | users.id | False |
| created_at | timestamptz | False | — | False |
| expires_at | timestamptz | False | — | False |

### shelves

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| user_id | uuid | False | users.id | False |
| name | varchar(100) | False | — | False |
| created_at | timestamptz | False | — | False |

### books

| Field | Type | PK | FK | Nullable |
|---|---|---|---|---|
| id | uuid | True | — | False |
| shelf_id | uuid | False | shelves.id | False |
| title | varchar(500) | False | — | False |
| author | varchar(500) | False | — | False |
| is_read | boolean | False | — | False |
| created_at | timestamptz | False | — | False |
<!-- sdlc:auto:end entities -->

<!-- sdlc:auto:start relationships -->
| Source | Target | Type |
|---|---|---|
| users | sessions | one-to-many |
| users | shelves | one-to-many |
| shelves | books | one-to-many |
<!-- sdlc:auto:end relationships -->

<!-- sdlc:auto:start er-diagram -->
```mermaid
erDiagram
  users {
    uuid id PK
    citext email
    text password_hash
    timestamptz created_at
  }
  sessions {
    text token PK
    uuid user_id FK
    timestamptz created_at
    timestamptz expires_at
  }
  shelves {
    uuid id PK
    uuid user_id FK
    varchar_100_ name
    timestamptz created_at
  }
  books {
    uuid id PK
    uuid shelf_id FK
    varchar_500_ title
    varchar_500_ author
    boolean is_read
    timestamptz created_at
  }
  users ||--o{ sessions : "one-to-many"
  users ||--o{ shelves : "one-to-many"
  shelves ||--o{ books : "one-to-many"
```
<!-- sdlc:auto:end er-diagram -->

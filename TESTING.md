# Testing book svelte flask

The platform keeps one test case sheet for this project. Each test case has an ID such as
`TC-102`. The platform runs the tests, reads their JUnit XML reports and finds the test for
each case by that ID. A test that does not carry its ID is not counted for any case.

## Naming rule

A test written for a test case carries the case's ID in its name: `tc102` (or `TC-102`)
for case TC-102. Only integration tests (pytest, under `backend/tests/integration/`) and
E2E tests (Playwright, under `e2e/`) carry IDs; unit tests (pytest elsewhere, Vitest) never do.

| Kind | Example |
|---|---|
| Integration (pytest) | `def test_tc102_taken_slot_returns_409(auth_client): ...` |
| E2E (Playwright) | `test("TC-102 a taken slot cannot be booked", ...)` |

One test per case. A test for a case never changes the case's expected result to match
the code: if the expectation is wrong, the case is fixed in the sheet, not in the test.
Unit tests that belong to no case need no ID.

## Reports

Every run writes a JUnit XML report to a fixed folder, `reports/junit/`:

| Command | Report |
|---|---|
| `npm run test` (frontend) | `frontend/reports/junit/vitest.xml` |
| `npm run test:e2e` (frontend) | `frontend/reports/junit/playwright.xml` |

The folder is not committed.

## End-to-end tests

Playwright specs live in `frontend/e2e/`. The E2E code is written at release, against the
whole app, not in each sprint. Sign in only through `adminCredentials()` from
`frontend/e2e/support/admin.ts`. Select an element by its test ID from the approved screen
spec when it has one, and otherwise by its role and accessible name (`getByRole`). With
`E2E_BASE_URL` set (for example the staging address) the suite runs against that deployed
app; without it, Playwright builds and serves this repository.

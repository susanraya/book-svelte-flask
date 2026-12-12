import { beforeEach, describe, expect, it, vi } from "vitest";

// The module sets its initial `location` from `window.location.pathname` at import time,
// and attaches its `popstate`/`storage` listeners once. Each test below needs a clean
// slate, so it resets modules and imports the router fresh after arranging the URL and
// the session token it should see.
async function loadRouterAt(path: string) {
  window.history.replaceState({}, "", path);
  vi.resetModules();
  const mod = await import("./router.svelte");
  return mod;
}

beforeEach(() => {
  window.localStorage.clear();
  window.history.replaceState({}, "", "/");
});

describe("router guard", () => {
  it("[AC-008] shows the sign-in page in place of a protected page requested while signed out", async () => {
    const { location, sessionGuard } = await loadRouterAt("/shelves");

    expect(location.path).toBe("/sign-in");
    expect(sessionGuard.redirected).toBe(true);
  });

  it("[AC-008] leaves a public path alone, and does not flag a redirect", async () => {
    const { location, sessionGuard } = await loadRouterAt("/sign-in");

    expect(location.path).toBe("/sign-in");
    expect(sessionGuard.redirected).toBe(false);
  });

  it("[AC-008] leaves a protected page alone when a session is present", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    const { location, sessionGuard } = await loadRouterAt("/shelves");

    expect(location.path).toBe("/shelves");
    expect(sessionGuard.redirected).toBe(false);
  });

  it("[AC-009] refuses a protected action attempted with no session and returns to sign-in", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    const { location, go, sessionGuard } = await loadRouterAt("/shelves");
    expect(location.path).toBe("/shelves");

    // The session ends (sign-out elsewhere, or expiry) and the person then attempts a
    // protected action: moving to another protected page.
    window.localStorage.removeItem("session_token");
    go("/shelf-detail");

    expect(location.path).toBe("/sign-in");
    expect(sessionGuard.redirected).toBe(true);
  });

  it("[AC-009] returns to sign-in when the session token is cleared by another tab", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    const { location } = await loadRouterAt("/shelves");
    expect(location.path).toBe("/shelves");

    // Another tab signing out (or this one's session expiring) clears the stored token,
    // which fires a `storage` event here even though nothing in this tab navigated.
    window.localStorage.removeItem("session_token");
    window.dispatchEvent(new StorageEvent("storage", { key: "session_token", newValue: null }));

    expect(location.path).toBe("/sign-in");
  });

  it("matches a path against a pattern with :param segments", async () => {
    const { matches } = await loadRouterAt("/sign-in");

    expect(matches("/shelves/:id/books", "/shelves/42/books")).toBe(true);
    expect(matches("/shelves/:id/books", "/shelves/42")).toBe(false);
  });
});

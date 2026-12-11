/**
 * The app's router: the current path as state, moved through the browser's history, and
 * route patterns with `:param` segments. Small on purpose -- the screens move by
 * `navigate(route)` and nothing else, and `App.svelte` maps a path to its screen.
 */
import { getSessionToken } from "./api";

// "/" normally, and the prefix a live preview is served under when built with one.
const BASE = import.meta.env.BASE_URL.replace(/\/$/, "");

// Reachable without a session: the sign-in page (and anywhere it redirects from).
// Every other path is protected and requires a server-side session (NFR-003).
const PUBLIC_PATHS = new Set(["/sign-in"]);

// Whether the last path check sent someone to sign-in in place of the page they asked
// for (AC-008) or the action they attempted (AC-009), as opposed to them landing on
// sign-in on their own (after sign-up, or sign-out). The sign-in screen reads this to
// decide whether to explain why it is showing.
export const sessionGuard = $state({ redirected: false });

/** `path`, or `/sign-in` in its place when `path` is protected and there is no session. */
function enforceSession(path: string): string {
  if (!PUBLIC_PATHS.has(path) && !getSessionToken()) {
    sessionGuard.redirected = true;
    return "/sign-in";
  }
  sessionGuard.redirected = false;
  return path;
}

function current(): string {
  const path = window.location.pathname;
  const raw = (path.startsWith(BASE) ? path.slice(BASE.length) : path) || "/";
  return enforceSession(raw);
}

export const location = $state({ path: current() });

window.addEventListener("popstate", () => {
  location.path = current();
});

// A session can also end from here while this tab sits on a protected page: another
// tab signing out, or this tab's own token being cleared once a session expires. Either
// way the token disappears from storage, which fires here, so a protected page does not
// linger once there is nothing behind it (NFR-003, AC-009).
window.addEventListener("storage", (event) => {
  if (event.key === "session_token") location.path = enforceSession(location.path);
});

/** Move to `path`, as a new history entry, or in place of the current one. */
export function go(path: string, replace = false): void {
  const target = enforceSession(path);
  window.history[replace ? "replaceState" : "pushState"]({}, "", BASE + target);
  location.path = target;
}

/** Whether `path` fits `pattern` (`/orders/:id` fits `/orders/7`). */
export function matches(pattern: string, path: string): boolean {
  const want = pattern.split("/").filter(Boolean);
  const have = path.split("/").filter(Boolean);
  return (
    want.length === have.length &&
    want.every((segment, index) => segment.startsWith(":") || segment === have[index])
  );
}

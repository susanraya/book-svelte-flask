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

/** `path`, or `/sign-in` in its place when `path` is protected and there is no session. */
function enforceSession(path: string): string {
  if (!PUBLIC_PATHS.has(path) && !getSessionToken()) return "/sign-in";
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

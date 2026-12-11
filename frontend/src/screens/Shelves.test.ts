import { render, fireEvent, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import Shelves from "./Shelves.svelte";

const { postMock, navigateMock } = vi.hoisted(() => ({
  postMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { POST: postMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  postMock.mockReset();
  navigateMock.mockReset();
  window.localStorage.clear();
});

describe("Shelves - sign out", () => {
  it("[AC-006] ends the session and returns to the sign-in page", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    postMock.mockResolvedValueOnce({ data: { status: "ok" }, error: undefined });

    render(Shelves);
    await tick();

    const signOutButton = screen.getByRole("button", { name: "Sign out" });
    await fireEvent.click(signOutButton);
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/auth/logout");
    expect(window.localStorage.getItem("session_token")).toBeNull();
    expect(navigateMock).toHaveBeenCalledWith("sign-in");
  });

  it("[AC-006] clears the stored session even when the server call fails", async () => {
    window.localStorage.setItem("session_token", crypto.randomUUID());
    postMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "unauthorized", message: "Session already ended." },
    });

    render(Shelves);
    await tick();

    const signOutButton = screen.getByRole("button", { name: "Sign out" });
    await fireEvent.click(signOutButton);
    await tick();
    await tick();

    expect(window.localStorage.getItem("session_token")).toBeNull();
    expect(navigateMock).toHaveBeenCalledWith("sign-in");
  });
});

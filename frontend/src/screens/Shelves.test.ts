import { render, fireEvent, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import Shelves from "./Shelves.svelte";

const { postMock, getMock, navigateMock } = vi.hoisted(() => ({
  postMock: vi.fn(),
  getMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { POST: postMock, GET: getMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  postMock.mockReset();
  getMock.mockReset();
  getMock.mockResolvedValue({ data: { shelves: [] }, error: undefined });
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

describe("Shelves - own shelves only", () => {
  it("[AC-010] lists only the shelves GET /shelves returns for the signed-in person", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: {
        shelves: [
          { id: "shf_1", name: "Fiction" },
          { id: "shf_2", name: "Poetry" },
        ],
      },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    expect(getMock).toHaveBeenCalledWith("/shelves");
    expect(screen.getByText("Fiction")).toBeTruthy();
    expect(screen.getByText("Poetry")).toBeTruthy();
    expect(screen.queryByText("Night shift reading")).toBeNull();
  });

  it("[AC-010] shows no shelves when the person has none of their own", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({ data: { shelves: [] }, error: undefined });

    render(Shelves);
    await tick();
    await tick();

    expect(screen.getByText("Nothing on the shelf list yet")).toBeTruthy();
  });

  it("[AC-010] shows an error and keeps nothing to retry when the list cannot load", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "unauthorized", message: "A valid session is required." },
    });

    render(Shelves);
    await tick();
    await tick();

    expect(
      screen.getByText("The server did not answer. Your shelves could not be loaded."),
    ).toBeTruthy();
  });
});

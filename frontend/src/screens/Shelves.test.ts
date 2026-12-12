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

describe("Shelves - create a shelf", () => {
  it("[AC-013] creates a shelf with a valid name and it appears in the list", async () => {
    postMock.mockResolvedValueOnce({
      data: { id: "shf_9", name: "Fiction" },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    const input = screen.getByLabelText("Shelf name");
    await fireEvent.input(input, { target: { value: "Fiction" } });
    await fireEvent.click(screen.getByRole("button", { name: "Create shelf" }));
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/shelves", { body: { name: "Fiction" } });
    expect(screen.getByText("Fiction")).toBeTruthy();
  });

  it("[AC-014] shows a taken-name message and does not create the shelf", async () => {
    postMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_name_taken", message: "That shelf name is already taken." },
    });

    render(Shelves);
    await tick();
    await tick();

    const input = screen.getByLabelText("Shelf name");
    await fireEvent.input(input, { target: { value: "Fiction" } });
    await fireEvent.click(screen.getByRole("button", { name: "Create shelf" }));
    await tick();
    await tick();

    expect(
      screen.getByText('That name is taken. You already have a shelf called "Fiction".'),
    ).toBeTruthy();
    expect(screen.getByText("Nothing on the shelf list yet")).toBeTruthy();
  });

  it("[AC-015] refuses an empty name without calling the server", async () => {
    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Create shelf" }));
    await tick();

    expect(screen.getByText("Give the shelf a name. An empty name will not save.")).toBeTruthy();
    expect(postMock).not.toHaveBeenCalled();
  });

  it("[AC-015] refuses a name longer than 100 characters without calling the server", async () => {
    render(Shelves);
    await tick();
    await tick();

    const longName = "x".repeat(101);
    const input = screen.getByLabelText("Shelf name");
    await fireEvent.input(input, { target: { value: longName } });
    await fireEvent.click(screen.getByRole("button", { name: "Create shelf" }));
    await tick();

    expect(
      screen.getByText("That name is 101 characters. Shelf names are at most 100."),
    ).toBeTruthy();
    expect(postMock).not.toHaveBeenCalled();
  });

  it("[AC-016] creates another uniquely named shelf with no cap on how many exist", async () => {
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
    postMock.mockResolvedValueOnce({
      data: { id: "shf_3", name: "Travel" },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    const input = screen.getByLabelText("Shelf name");
    await fireEvent.input(input, { target: { value: "Travel" } });
    await fireEvent.click(screen.getByRole("button", { name: "Create shelf" }));
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/shelves", { body: { name: "Travel" } });
    expect(screen.getByText("Fiction")).toBeTruthy();
    expect(screen.getByText("Poetry")).toBeTruthy();
    expect(screen.getByText("Travel")).toBeTruthy();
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

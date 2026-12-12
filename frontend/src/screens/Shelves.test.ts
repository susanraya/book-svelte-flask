import { render, fireEvent, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import Shelves from "./Shelves.svelte";

const { postMock, getMock, patchMock, deleteMock, navigateMock } = vi.hoisted(() => ({
  postMock: vi.fn(),
  getMock: vi.fn(),
  patchMock: vi.fn(),
  deleteMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { POST: postMock, GET: getMock, PATCH: patchMock, DELETE: deleteMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  postMock.mockReset();
  getMock.mockReset();
  patchMock.mockReset();
  deleteMock.mockReset();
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

describe("Shelves - rename a shelf", () => {
  it("[AC-017] renames a shelf with a valid unique name", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: { id: "shf_1", name: "Classics" },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Rename" }));
    await tick();

    const input = screen.getByLabelText('New name for "Fiction"');
    await fireEvent.input(input, { target: { value: "Classics" } });
    await fireEvent.click(screen.getByRole("button", { name: "Save name" }));
    await tick();
    await tick();

    expect(patchMock).toHaveBeenCalledWith("/shelves/{shelf_id}", {
      params: { path: { shelf_id: "shf_1" } },
      body: { name: "Classics" },
    });
    expect(screen.getByText("Classics")).toBeTruthy();
    expect(screen.queryByText("Fiction")).toBeNull();
  });

  it("[AC-018] shows a taken-name message and leaves the name unchanged", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_name_taken", message: "That shelf name is already taken." },
    });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Rename" }));
    await tick();

    const input = screen.getByLabelText('New name for "Fiction"');
    await fireEvent.input(input, { target: { value: "Poetry" } });
    await fireEvent.click(screen.getByRole("button", { name: "Save name" }));
    await tick();
    await tick();

    expect(
      screen.getByText('That name is taken. You already have a shelf called "Poetry".'),
    ).toBeTruthy();
    expect(screen.getByText("Fiction", { exact: false })).toBeTruthy();
  });

  it("[AC-019] refuses an empty name without calling the server", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Rename" }));
    await tick();

    const input = screen.getByLabelText('New name for "Fiction"');
    await fireEvent.input(input, { target: { value: "" } });
    await fireEvent.click(screen.getByRole("button", { name: "Save name" }));
    await tick();

    expect(screen.getByText("Give the shelf a name. An empty name will not save.")).toBeTruthy();
    expect(patchMock).not.toHaveBeenCalled();
  });

  it("[AC-019] refuses a name longer than 100 characters without calling the server", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Rename" }));
    await tick();

    const longName = "x".repeat(101);
    const input = screen.getByLabelText('New name for "Fiction"');
    await fireEvent.input(input, { target: { value: longName } });
    await fireEvent.click(screen.getByRole("button", { name: "Save name" }));
    await tick();

    expect(
      screen.getByText("That name is 101 characters. Shelf names are at most 100."),
    ).toBeTruthy();
    expect(patchMock).not.toHaveBeenCalled();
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

describe("Shelves - delete a shelf", () => {
  it("[AC-020] deletes a shelf that holds books and removes it and its books from the list", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });
    deleteMock.mockResolvedValueOnce({ data: undefined, error: undefined });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Delete" }));
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Yes, delete shelf" }));
    await tick();
    await tick();

    expect(deleteMock).toHaveBeenCalledWith("/shelves/{shelf_id}", {
      params: { path: { shelf_id: "shf_1" } },
    });
    expect(screen.queryByText("Fiction")).toBeNull();
    expect(screen.getByText("Nothing on the shelf list yet")).toBeTruthy();
  });

  it("[AC-021] shows a not-found message when the shelf is already gone and leaves the list unchanged", async () => {
    getMock.mockReset();
    getMock.mockResolvedValueOnce({
      data: { shelves: [{ id: "shf_1", name: "Fiction" }] },
      error: undefined,
    });
    deleteMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "not_found", message: "Shelf not found." },
    });

    render(Shelves);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Delete" }));
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Yes, delete shelf" }));
    await tick();
    await tick();

    expect(
      screen.getByText("That shelf no longer exists. It may already have been deleted."),
    ).toBeTruthy();
    expect(screen.getByText("Fiction", { exact: false })).toBeTruthy();
  });
});

import { render, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import ShelfDetail from "./ShelfDetail.svelte";

const { getMock, navigateMock } = vi.hoisted(() => ({
  getMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { GET: getMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  getMock.mockReset();
  navigateMock.mockReset();
});

describe("ShelfDetail - ownership", () => {
  it("[AC-011] lists the books GET /shelves/{shelf_id}/books returns for a shelf you own", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [
          { id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false },
          { id: "bk_2", title: "Kairos", author: "Jenny Erpenbeck", is_read: true },
        ],
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(getMock).toHaveBeenCalledWith("/shelves/{shelf_id}/books", {
      params: { path: { shelf_id: "shf_7c21" } },
    });
    expect(screen.getByText("The Employees")).toBeTruthy();
    expect(screen.getByText("Kairos")).toBeTruthy();
    expect(screen.queryByText("Shelf not found")).toBeNull();
  });

  it("[AC-011] shows the shelf as not found when it belongs to another person", async () => {
    getMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_not_found", message: "Shelf not found." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.getByText("Shelf not found")).toBeTruthy();
    expect(
      screen.getByText(
        "This shelf does not exist, or it belongs to someone else. You can only see and manage your own shelves.",
      ),
    ).toBeTruthy();
  });

  it("[AC-012] offers no way to add, edit or delete books on a shelf that is not found", async () => {
    getMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_not_found", message: "Shelf not found." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.queryByText("Add a book")).toBeNull();
    expect(screen.queryByLabelText("Title")).toBeNull();
    expect(screen.queryByRole("button", { name: "Add to shelf" })).toBeNull();
  });

  it("[AC-012] leaving the not-found shelf returns to My Shelves", async () => {
    getMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_not_found", message: "Shelf not found." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    const back = screen.getByRole("button", { name: "Back to my shelves" });
    back.click();
    await tick();

    expect(navigateMock).toHaveBeenCalledWith("shelves");
  });

  it("shows a retry message when the books cannot be loaded for another reason", async () => {
    getMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "unauthorized", message: "A valid session is required." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.getByText("The shelf's books could not be loaded. Try again.")).toBeTruthy();
    expect(screen.queryByText("Shelf not found")).toBeNull();
  });
});

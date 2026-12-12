import { fireEvent, render, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import ShelfDetail from "./ShelfDetail.svelte";

const { getMock, postMock, navigateMock } = vi.hoisted(() => ({
  getMock: vi.fn(),
  postMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { GET: getMock, POST: postMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  getMock.mockReset();
  postMock.mockReset();
  navigateMock.mockReset();
  getMock.mockResolvedValue({ data: { books: [] }, error: undefined });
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

describe("ShelfDetail - add a book", () => {
  it("[AC-022] adds a book with a title and an author as not-read and shows it on the shelf", async () => {
    postMock.mockResolvedValueOnce({
      data: {
        id: "bk_9",
        title: "Convenience Store Woman",
        author: "Sayaka Murata",
        is_read: false,
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.input(screen.getByLabelText("Title"), {
      target: { value: "Convenience Store Woman" },
    });
    await fireEvent.input(screen.getByLabelText("Author"), { target: { value: "Sayaka Murata" } });
    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/shelves/{shelf_id}/books", {
      params: { path: { shelf_id: "shf_7c21" } },
      body: { title: "Convenience Store Woman", author: "Sayaka Murata" },
    });
    expect(screen.getByText("Convenience Store Woman")).toBeTruthy();
    expect(screen.getByText("Sayaka Murata")).toBeTruthy();
  });

  it("[AC-023] submitting without a title shows an in-page message that title and author are required", async () => {
    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.input(screen.getByLabelText("Author"), { target: { value: "Sayaka Murata" } });
    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();

    expect(screen.getAllByText("Title and author are required.").length).toBeGreaterThan(0);
    expect(postMock).not.toHaveBeenCalled();
  });

  it("[AC-023] submitting without an author shows an in-page message that title and author are required", async () => {
    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.input(screen.getByLabelText("Title"), { target: { value: "Kairos" } });
    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();

    expect(screen.getAllByText("Title and author are required.").length).toBeGreaterThan(0);
    expect(postMock).not.toHaveBeenCalled();
  });

  it("[AC-023] submitting with both fields empty does not add a book", async () => {
    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();

    expect(screen.getAllByText("Title and author are required.").length).toBeGreaterThan(0);
    expect(postMock).not.toHaveBeenCalled();
  });
});

describe("ShelfDetail - book list display", () => {
  it("[AC-024] lists the shelf's books newest-first, each with title, author and read status", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [
          { id: "bk_newest", title: "Kairos", author: "Jenny Erpenbeck", is_read: true },
          { id: "bk_older", title: "The Employees", author: "Olga Ravn", is_read: false },
        ],
      },
      error: undefined,
    });

    const { container } = render(ShelfDetail);
    await tick();
    await tick();

    const titles = Array.from(container.querySelectorAll("li p")).map((el) => el.textContent);
    const kairosIndex = titles.findIndex((t) => t === "Kairos");
    const employeesIndex = titles.findIndex((t) => t === "The Employees");
    expect(kairosIndex).toBeGreaterThanOrEqual(0);
    expect(employeesIndex).toBeGreaterThan(kairosIndex);

    expect(screen.getByText("Kairos")).toBeTruthy();
    expect(screen.getByText("Jenny Erpenbeck")).toBeTruthy();
    expect(screen.getByText("The Employees")).toBeTruthy();
    expect(screen.getByText("Olga Ravn")).toBeTruthy();
    expect(screen.getAllByText("Read").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Not read").length).toBeGreaterThan(0);
  });

  it("[AC-025] shows the shelf with an empty book list and no error when it has no books", async () => {
    getMock.mockResolvedValueOnce({ data: { books: [] }, error: undefined });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.getByText("No books yet")).toBeTruthy();
    expect(
      screen.getByText(
        "This shelf has no books yet. Add a title and author above and it appears here first.",
      ),
    ).toBeTruthy();
    expect(screen.queryByText("Shelf not found")).toBeNull();
    expect(screen.queryByText("The shelf's books could not be loaded. Try again.")).toBeNull();
  });
});

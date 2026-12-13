import { fireEvent, render, screen } from "@testing-library/svelte";
import { tick } from "svelte";
import { describe, expect, it, vi, beforeEach } from "vitest";

import ShelfDetail from "./ShelfDetail.svelte";

const { getMock, postMock, patchMock, deleteMock, navigateMock } = vi.hoisted(() => ({
  getMock: vi.fn(),
  postMock: vi.fn(),
  patchMock: vi.fn(),
  deleteMock: vi.fn(),
  navigateMock: vi.fn(),
}));

vi.mock("@/api/client", () => ({
  api: { GET: getMock, POST: postMock, PATCH: patchMock, DELETE: deleteMock },
}));

vi.mock("@/lib/navigate", () => ({
  useNavigate: () => navigateMock,
}));

beforeEach(() => {
  getMock.mockReset();
  postMock.mockReset();
  patchMock.mockReset();
  deleteMock.mockReset();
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

  it("[AC-031] does not add the book and shows an in-page message when the shelf is full", async () => {
    postMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "shelf_full", message: "This shelf is full." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.input(screen.getByLabelText("Title"), { target: { value: "Flights" } });
    await fireEvent.input(screen.getByLabelText("Author"), {
      target: { value: "Olga Tokarczuk" },
    });
    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/shelves/{shelf_id}/books", {
      params: { path: { shelf_id: "shf_7c21" } },
      body: { title: "Flights", author: "Olga Tokarczuk" },
    });
    expect(
      screen.getByText('This shelf is full. Delete a book to make room for "Flights".'),
    ).toBeTruthy();
    expect(screen.queryByText("Flights")).toBeNull();
  });

  it("[AC-033] adds the book once the shelf has dropped below the limit after a deletion", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });
    deleteMock.mockResolvedValueOnce({ data: {}, error: undefined });
    postMock.mockResolvedValueOnce({
      data: { id: "bk_9", title: "Flights", author: "Olga Tokarczuk", is_read: false },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Delete "The Employees"' }));
    await tick();
    await fireEvent.click(screen.getByRole("button", { name: "Delete book" }));
    await tick();
    await tick();

    await fireEvent.input(screen.getByLabelText("Title"), { target: { value: "Flights" } });
    await fireEvent.input(screen.getByLabelText("Author"), {
      target: { value: "Olga Tokarczuk" },
    });
    await fireEvent.click(screen.getByRole("button", { name: "Add to shelf" }));
    await tick();
    await tick();

    expect(postMock).toHaveBeenCalledWith("/shelves/{shelf_id}/books", {
      params: { path: { shelf_id: "shf_7c21" } },
      body: { title: "Flights", author: "Olga Tokarczuk" },
    });
    expect(screen.getByText("Flights")).toBeTruthy();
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

describe("ShelfDetail - toggle read status", () => {
  it("[AC-026] marks a not-read book as read and calls the PATCH endpoint", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: { id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: true },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.getAllByText("Not read").length).toBeGreaterThan(0);
    await fireEvent.click(screen.getByRole("button", { name: 'Mark "The Employees" as read' }));
    await tick();
    await tick();

    expect(patchMock).toHaveBeenCalledWith("/books/{book_id}", {
      params: { path: { book_id: "bk_1" } },
      body: { title: "The Employees", author: "Olga Ravn", is_read: true },
    });
    expect(screen.getAllByText("Read").length).toBeGreaterThan(0);
    expect(screen.getByText('"The Employees" is now marked read.')).toBeTruthy();
  });

  it("[AC-027] marks a read book as not-read and calls the PATCH endpoint", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_2", title: "Kairos", author: "Jenny Erpenbeck", is_read: true }],
      },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: { id: "bk_2", title: "Kairos", author: "Jenny Erpenbeck", is_read: false },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    expect(screen.getAllByText("Read").length).toBeGreaterThan(0);
    await fireEvent.click(screen.getByRole("button", { name: 'Mark "Kairos" as not read' }));
    await tick();
    await tick();

    expect(patchMock).toHaveBeenCalledWith("/books/{book_id}", {
      params: { path: { book_id: "bk_2" } },
      body: { title: "Kairos", author: "Jenny Erpenbeck", is_read: false },
    });
    expect(screen.getAllByText("Not read").length).toBeGreaterThan(0);
    expect(screen.getByText('"Kairos" is now marked not read.')).toBeTruthy();
  });

  it("[AC-026] shows a retry message and keeps the book unread when the PATCH call fails", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_3", title: "Flights", author: "Olga Tokarczuk", is_read: false }],
      },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "not_found", message: "Book not found." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Mark "Flights" as read' }));
    await tick();
    await tick();

    expect(screen.getByText('"Flights" could not be updated. Try again.')).toBeTruthy();
    expect(screen.getAllByText("Not read").length).toBeGreaterThan(0);
  });
});

describe("ShelfDetail - edit a book", () => {
  it("[AC-028] saves a changed title and author, keeping the book's place on the shelf", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [
          { id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false },
          { id: "bk_2", title: "Kairos", author: "Jenny Erpenbeck", is_read: true },
        ],
      },
      error: undefined,
    });
    patchMock.mockResolvedValueOnce({
      data: { id: "bk_1", title: "The Employees (revised)", author: "O. Ravn", is_read: false },
      error: undefined,
    });

    const { container } = render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Edit "The Employees"' }));
    await tick();

    const titleInput = screen.getByDisplayValue("The Employees");
    const authorInput = screen.getByDisplayValue("Olga Ravn");
    await fireEvent.input(titleInput, { target: { value: "The Employees (revised)" } });
    await fireEvent.input(authorInput, { target: { value: "O. Ravn" } });
    await fireEvent.click(screen.getByRole("button", { name: "Save changes" }));
    await tick();
    await tick();

    expect(patchMock).toHaveBeenCalledWith("/books/{book_id}", {
      params: { path: { book_id: "bk_1" } },
      body: { title: "The Employees (revised)", author: "O. Ravn", is_read: false },
    });
    expect(screen.getByText("The Employees (revised)")).toBeTruthy();
    expect(screen.getByText("O. Ravn")).toBeTruthy();
    expect(screen.getByText('Saved changes to "The Employees (revised)".')).toBeTruthy();

    const titles = Array.from(container.querySelectorAll("li p")).map((el) => el.textContent);
    const revisedIndex = titles.findIndex((t) => t === "The Employees (revised)");
    const kairosIndex = titles.findIndex((t) => t === "Kairos");
    expect(revisedIndex).toBe(0);
    expect(kairosIndex).toBe(2);
  });

  it("[AC-029] clearing the title keeps an in-page message that title and author are required and does not save", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Edit "The Employees"' }));
    await tick();

    const titleInput = screen.getByDisplayValue("The Employees");
    await fireEvent.input(titleInput, { target: { value: "" } });
    await fireEvent.click(screen.getByRole("button", { name: "Save changes" }));
    await tick();

    expect(screen.getByText("Title and author are required.")).toBeTruthy();
    expect(patchMock).not.toHaveBeenCalled();
    expect(screen.getByDisplayValue("Olga Ravn")).toBeTruthy();
  });

  it("[AC-029] clearing the author keeps an in-page message that title and author are required and does not save", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Edit "The Employees"' }));
    await tick();

    const authorInput = screen.getByDisplayValue("Olga Ravn");
    await fireEvent.input(authorInput, { target: { value: "   " } });
    await fireEvent.click(screen.getByRole("button", { name: "Save changes" }));
    await tick();

    expect(screen.getByText("Title and author are required.")).toBeTruthy();
    expect(patchMock).not.toHaveBeenCalled();
    expect(screen.getByDisplayValue("The Employees")).toBeTruthy();
  });

  it("[AC-028] cancelling an edit discards changes and leaves the book unchanged", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Edit "The Employees"' }));
    await tick();

    const titleInput = screen.getByDisplayValue("The Employees");
    await fireEvent.input(titleInput, { target: { value: "Something else" } });
    await fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    await tick();

    expect(patchMock).not.toHaveBeenCalled();
    expect(screen.getByText("The Employees")).toBeTruthy();
    expect(screen.queryByText("Something else")).toBeNull();
  });
});

describe("ShelfDetail - delete a book", () => {
  it("[AC-030] removes a book from the shelf and it no longer appears in the list", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [
          { id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false },
          { id: "bk_2", title: "Kairos", author: "Jenny Erpenbeck", is_read: true },
        ],
      },
      error: undefined,
    });
    deleteMock.mockResolvedValueOnce({ data: {}, error: undefined });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Delete "The Employees"' }));
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Delete book" }));
    await tick();
    await tick();

    expect(deleteMock).toHaveBeenCalledWith("/books/{book_id}", {
      params: { path: { book_id: "bk_1" } },
    });
    expect(screen.queryByText("The Employees")).toBeNull();
    expect(screen.getByText("Kairos")).toBeTruthy();
    expect(
      screen.getByText('Deleted "The Employees". One space is free on this shelf.'),
    ).toBeTruthy();
  });

  it("[AC-030] keeping the book on cancel does not call the delete endpoint and leaves it listed", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Delete "The Employees"' }));
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Keep it" }));
    await tick();

    expect(deleteMock).not.toHaveBeenCalled();
    expect(screen.getByText("The Employees")).toBeTruthy();
  });

  it("[AC-030] shows a retry message and keeps the book listed when the delete call fails", async () => {
    getMock.mockResolvedValueOnce({
      data: {
        books: [{ id: "bk_1", title: "The Employees", author: "Olga Ravn", is_read: false }],
      },
      error: undefined,
    });
    deleteMock.mockResolvedValueOnce({
      data: undefined,
      error: { error: "not_found", message: "Book not found." },
    });

    render(ShelfDetail);
    await tick();
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: 'Delete "The Employees"' }));
    await tick();

    await fireEvent.click(screen.getByRole("button", { name: "Delete book" }));
    await tick();
    await tick();

    expect(screen.getByText('"The Employees" could not be deleted. Try again.')).toBeTruthy();
    expect(screen.getByText("The Employees")).toBeTruthy();
  });
});

import { describe, it, expect, vi, beforeEach } from "vitest";
import { useBookStore } from "../../../src/store/bookStore";
import { bookService } from "../../../src/services";

// Mock bookService
vi.mock("../../../src/services", async (importOriginal) => {
  const actual: any = await importOriginal();
  return {
    ...actual,
    bookService: {
      getBooks: vi.fn(),
      getBook: vi.fn(),
      createBook: vi.fn(),
      updateBook: vi.fn(),
      deleteBook: vi.fn(),
    },
  };
});

describe("Book Store", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("fetches books successfully", async () => {
    const mockBooks = [{ id: 1, title: "Book 1" }];
    (bookService.getBooks as any).mockResolvedValue(mockBooks);

    await useBookStore.getState().fetchBooks();

    const state = useBookStore.getState();
    expect(state.books).toEqual(mockBooks);
    expect(state.isLoading).toBe(false);
  });

  it("handles fetch book details", async () => {
    const mockBook = { id: 1, title: "Book 1" };
    (bookService.getBook as any).mockResolvedValue(mockBook);

    await useBookStore.getState().fetchBook(1);

    const state = useBookStore.getState();
    expect(state.currentBook).toEqual(mockBook);
    expect(state.isLoading).toBe(false);
  });

  it("adds a new book to the list", async () => {
    const newBook = { id: 2, title: "New Book" };
    (bookService.createBook as any).mockResolvedValue(newBook);

    // Set initial books
    useBookStore.setState({ books: [{ id: 1, title: "Old" }] as any });

    await useBookStore.getState().createBook(new FormData());

    const state = useBookStore.getState();
    expect(state.books).toHaveLength(2);
    expect(state.books[0]).toEqual(newBook);
  });

  it("removes a book from the list", async () => {
    (bookService.deleteBook as any).mockResolvedValue(undefined);
    useBookStore.setState({ books: [{ id: 1, title: "Delete Me" }] as any });

    await useBookStore.getState().deleteBook(1);

    const state = useBookStore.getState();
    expect(state.books).toHaveLength(0);
  });
});

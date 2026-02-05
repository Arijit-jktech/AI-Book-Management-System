import { describe, it, expect, vi, beforeEach } from "vitest";
import axios from "axios";
import { authService, bookService, aiService } from "../../../src/services";

// Mock axios
vi.mock("axios", () => {
  const mockAxios = {
    create: vi.fn(),
    interceptors: {
      request: { use: vi.fn(), eject: vi.fn() },
      response: { use: vi.fn(), eject: vi.fn() },
    },
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
    defaults: { headers: { common: {} } },
  };
  mockAxios.create.mockReturnValue(mockAxios);
  return {
    default: mockAxios,
    ...mockAxios,
  };
});

describe("Frontend API Services", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("Auth Service", () => {
    it("calls login endpoint correctly", async () => {
      const mockResponse = { data: { user: {}, access_token: "token" } };
      (axios.post as any).mockResolvedValue(mockResponse);

      await authService.login("user", "pass");

      expect(axios.post).toHaveBeenCalledWith(
        "/auth/login",
        {
          username: "user",
          password: "pass",
        },
        undefined,
      );
    });

    it("handles logout", () => {
      authService.logout();
      expect(localStorage.getItem("access_token")).toBe(null);
    });
  });

  describe("Book Service", () => {
    it("fetches books list", async () => {
      const mockBooks = [{ id: 1, title: "Book" }];
      (axios.get as any).mockResolvedValue({ data: mockBooks });

      const result = await bookService.getBooks();

      expect(result).toEqual(mockBooks);
      expect(axios.get).toHaveBeenCalledWith(
        "/books?skip=0&limit=100",
        undefined,
      );
    });

    it("posts a new book", async () => {
      const mockBook = { id: 1, title: "New" };
      (axios.post as any).mockResolvedValue({ data: mockBook });

      const formData = new FormData();
      const result = await bookService.createBook(formData);

      expect(result).toEqual(mockBook);
      expect(axios.post).toHaveBeenCalledWith(
        "/books",
        formData,
        expect.any(Object),
      );
    });

    it("fetches recommendations", async () => {
      const mockRecs = [{ id: 1, title: "Recommended" }];
      (axios.get as any).mockResolvedValue({ data: mockRecs });

      const result = await bookService.getRecommendations();

      expect(result).toEqual(mockRecs);
      expect(axios.get).toHaveBeenCalledWith("/recommendations", undefined);
    });
  });

  describe("AI Service", () => {
    it("posts a QA request", async () => {
      (axios.post as any).mockResolvedValue({ data: { answer: "42" } });

      const result = await aiService.askQuestion({
        question: "meaning?",
        book_id: 1,
      });

      expect(result.answer).toBe("42");
      expect(axios.post).toHaveBeenCalledWith(
        "/ai/qa",
        {
          question: "meaning?",
          book_id: 1,
        },
        undefined,
      );
    });
  });
});

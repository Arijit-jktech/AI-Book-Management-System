import api from "./api";
import type { Book, Review, UserPreference } from "../types";

export const bookService = {
  // ... existing methods (assuming they exist, will rewrite common ones to be safe)

  async getBooks(skip = 0, limit = 100): Promise<Book[]> {
    const response = await api.get<Book[]>(
      `/books?skip=${skip}&limit=${limit}`,
    );
    return response.data;
  },

  async getBook(id: number): Promise<Book> {
    const response = await api.get<Book>(`/books/${id}`);
    return response.data;
  },

  async createBook(bookData: FormData): Promise<Book> {
    const response = await api.post<Book>("/books", bookData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  async deleteBook(id: number): Promise<void> {
    await api.delete(`/books/${id}`);
  },

  // New Methods
  async createReview(
    bookId: number,
    rating: number,
    text: string,
  ): Promise<Review> {
    const response = await api.post<Review>(`/books/${bookId}/reviews`, {
      rating,
      review_text: text,
    });
    return response.data;
  },

  async getRecommendations(): Promise<Book[]> {
    const response = await api.get<Book[]>("/recommendations");
    return response.data;
  },

  async getUserPreferences(): Promise<UserPreference> {
    try {
      const response = await api.get<UserPreference>(
        "/recommendations/preferences",
      );
      return response.data;
    } catch (e) {
      // If 404, return empty/default
      return {
        id: 0,
        user_id: 0,
        favorite_genres: "",
        favorite_authors: "",
        reading_level: "",
        interests: "",
      } as UserPreference;
    }
  },

  async updateBook(id: number, bookData: Partial<Book>): Promise<Book> {
    const response = await api.put<Book>(`/books/${id}`, bookData);
    return response.data;
  },

  async updateUserPreferences(
    prefs: Partial<UserPreference>,
  ): Promise<UserPreference> {
    const response = await api.put<UserPreference>(
      "/recommendations/preferences",
      prefs,
    );
    return response.data;
  },
};

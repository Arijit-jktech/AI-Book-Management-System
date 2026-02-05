import { describe, it, expect, vi, beforeEach } from "vitest";
import { useAuthStore } from "../../../src/store/authStore";
import { authService } from "../../../src/services";

// Mock authService
vi.mock("../../../src/services", () => ({
  authService: {
    login: vi.fn(),
    register: vi.fn(),
    logout: vi.fn(),
    getCurrentUser: vi.fn(),
  },
}));

describe("Auth Store", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    // Reset store state manually if needed, or just rely on clearAllMocks for the service
  });

  it("handles successful login", async () => {
    const mockUser = { id: 1, username: "testuser", email: "test@example.com" };
    const mockResponse = { user: mockUser, access_token: "fake-token" };
    (authService.login as any).mockResolvedValue(mockResponse);

    await useAuthStore.getState().login("testuser", "password");

    const state = useAuthStore.getState();
    expect(state.user).toEqual(mockUser);
    expect(state.token).toBe("fake-token");
    expect(state.isLoading).toBe(false);
  });

  it("handles login failure", async () => {
    const error = new Error("Invalid credentials");
    (authService.login as any).mockRejectedValue(error);

    try {
      await useAuthStore.getState().login("testuser", "wrong");
    } catch (e) {
      // Expected
    }

    const state = useAuthStore.getState();
    expect(state.error).toBe("Invalid credentials");
    expect(state.isLoading).toBe(false);
  });

  it("handles logout", () => {
    useAuthStore.getState().logout();

    expect(authService.logout).toHaveBeenCalled();
    const state = useAuthStore.getState();
    expect(state.user).toBe(null);
    expect(state.token).toBe(null);
  });
});

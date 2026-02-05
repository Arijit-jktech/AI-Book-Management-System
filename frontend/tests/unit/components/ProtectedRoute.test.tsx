import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { ProtectedRoute } from "../../../src/components/ProtectedRoute";
import { useAuthStore } from "../../../src/store";
import { MemoryRouter, Routes, Route } from "react-router-dom";

// Mock auth store
vi.mock("../../../src/store", () => ({
  useAuthStore: vi.fn(),
}));

describe("ProtectedRoute Component", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("redirects to login if user is not authenticated", () => {
    (useAuthStore as any).mockReturnValue({ user: null });
    (useAuthStore as any).getState = vi.fn().mockReturnValue({ initializeFromStorage: vi.fn() });

    render(
      <MemoryRouter initialEntries={["/protected"]}>
        <Routes>
          <Route path="/login" element={<div>Login Page</div>} />
          <Route path="/protected" element={
            <ProtectedRoute>
              <div>Protected Content</div>
            </ProtectedRoute>
          } />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText("Login Page")).toBeInTheDocument();
    expect(screen.queryByText("Protected Content")).not.toBeInTheDocument();
  });

  it("renders children if user is authenticated", () => {
    (useAuthStore as any).mockReturnValue({ user: { id: 1, role: "user" } });
    (useAuthStore as any).getState = vi.fn().mockReturnValue({ initializeFromStorage: vi.fn() });

    render(
      <MemoryRouter initialEntries={["/protected"]}>
        <Routes>
          <Route path="/protected" element={
            <ProtectedRoute>
              <div>Protected Content</div>
            </ProtectedRoute>
          } />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText("Protected Content")).toBeInTheDocument();
  });

  it("redirects to home if role is not sufficient", () => {
    (useAuthStore as any).mockReturnValue({ user: { id: 1, role: "user" } });
    (useAuthStore as any).getState = vi.fn().mockReturnValue({ initializeFromStorage: vi.fn() });

    render(
      <MemoryRouter initialEntries={["/protected"]}>
        <Routes>
          <Route path="/" element={<div>Home Page</div>} />
          <Route path="/protected" element={
            <ProtectedRoute requiredRole="admin">
              <div>Admin Only Content</div>
            </ProtectedRoute>
          } />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText("Home Page")).toBeInTheDocument();
    expect(screen.queryByText("Admin Only Content")).not.toBeInTheDocument();
  });
});

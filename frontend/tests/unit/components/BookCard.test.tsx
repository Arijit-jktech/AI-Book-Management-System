import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { BookCard } from "../../../src/components/BookCard";

describe("BookCard Component", () => {
  const mockBook = {
    id: 1,
    title: "Test Book",
    author: "Test Author",
    average_rating: 4.5,
    genre: "Fiction",
    description: "This is a test book description that should be truncated if it's too long.",
  };

  it("renders book information correctly", () => {
    render(<BookCard book={mockBook as any} />);
    
    expect(screen.getByText("Test Book")).toBeInTheDocument();
    expect(screen.getByText("by Test Author")).toBeInTheDocument();
    expect(screen.getByText("Fiction")).toBeInTheDocument();
  });

  it("calls onView when View button is clicked", () => {
    const handleView = vi.fn();
    render(<BookCard book={mockBook as any} onView={handleView} />);
    
    fireEvent.click(screen.getByText("View"));
    expect(handleView).toHaveBeenCalledWith(1);
  });

  it("calls onDelete when Delete button is clicked", () => {
    const handleDelete = vi.fn();
    render(<BookCard book={mockBook as any} onDelete={handleDelete} />);
    
    fireEvent.click(screen.getByText("Delete"));
    expect(handleDelete).toHaveBeenCalledWith(1);
  });
});

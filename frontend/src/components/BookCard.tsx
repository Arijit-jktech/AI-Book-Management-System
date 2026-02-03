/**
 * BookCard Component
 */

import React from 'react';
import type { Book } from '../types';
import '../styles/card.css';

interface BookCardProps {
  book: Book;
  onDelete?: (id: number) => void;
  onView?: (id: number) => void;
}

export const BookCard: React.FC<BookCardProps> = ({
  book,
  onDelete,
  onView,
}) => {
  return (
    <div className="book-card">
      <div className="book-card-header">
        <h3 className="book-title">{book.title}</h3>
        <span>{book.average_rating} ⭐</span>
      </div>

      <p className="book-author">by {book.author}</p>

      {book.genre && <p className="book-genre">{book.genre}</p>}

      {book.description && (
        <p className="book-description">{book.description.substring(0, 100)}...</p>
      )}

      <div className="book-card-footer">
        {onView && (
          <button className="btn-link" onClick={() => onView(book.id)}>
            View
          </button>
        )}
        {onDelete && (
          <button className="btn-link btn-danger" onClick={() => onDelete(book.id)}>
            Delete
          </button>
        )}
      </div>
    </div>
  );
};

/**
 * Books List Page
 */

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useBookStore } from '../store';
import { Layout, BookCard, Button, Loading } from '../components';
import { FiPlus, FiBookOpen, FiSearch } from 'react-icons/fi';

export const BooksListPage: React.FC = () => {
  const navigate = useNavigate();
  const { books, isLoading, error, fetchBooks, deleteBook } = useBookStore();
  const [currentPage, setCurrentPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const booksPerPage = 6;

  useEffect(() => {
    fetchBooks(0, 100);
  }, [fetchBooks]);

  const filteredBooks = books.filter(book => 
    book.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    book.author.toLowerCase().includes(searchQuery.toLowerCase()) ||
    book.genre?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const totalPages = Math.ceil(filteredBooks.length / booksPerPage);
  const startIndex = (currentPage - 1) * booksPerPage;
  const paginatedBooks = filteredBooks.slice(startIndex, startIndex + booksPerPage);

  if (isLoading) return <Layout><Loading message="Loading your collection..." /></Layout>;

  return (
    <Layout>
      <div className="page-container space-y-8">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="space-y-1">
            <h1 className="text-3xl font-bold text-slate-900">Your Library</h1>
            <p className="text-slate-500">Manage your collection and explore AI insights.</p>
          </div>
          <Button 
            onClick={() => navigate('/books/new')} 
            variant="primary"
            className="group"
          >
            <FiPlus className="mr-2 group-hover:rotate-90 transition-transform" />
            Add New Book
          </Button>
        </div>

        {error && (
          <div className="p-4 bg-red-50 border border-red-100 text-red-700 rounded-xl flex items-center gap-3">
             <div className="h-2 w-2 bg-red-500 rounded-full animate-pulse" />
             {error}
          </div>
        )}

        <div className="relative group">
          <FiSearch className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-primary-500 transition-colors" />
          <input 
            type="text"
            placeholder="Search by title, author, or genre..."
            className="w-full pl-10 pr-4 py-3 bg-white border border-slate-200 rounded-xl focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none shadow-sm transition-all"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              setCurrentPage(1);
            }}
          />
        </div>

        {filteredBooks.length === 0 ? (
          <div className="bg-white border-2 border-dashed border-slate-200 rounded-2xl p-12 text-center space-y-4">
            <div className="mx-auto w-16 h-16 bg-slate-50 text-slate-400 rounded-full flex items-center justify-center">
              <FiBookOpen size={32} />
            </div>
            <div className="max-w-xs mx-auto space-y-2">
              <h3 className="text-lg font-bold text-slate-900">No books found</h3>
              <p className="text-slate-500 text-sm">
                {searchQuery 
                  ? `We couldn't find anything matching "${searchQuery}"`
                  : "Start building your digital library by adding your first book."}
              </p>
            </div>
            {!searchQuery && (
              <Button onClick={() => navigate('/books/new')} variant="primary">
                Add Your First Book
              </Button>
            )}
            {searchQuery && (
              <button 
                onClick={() => setSearchQuery('')}
                className="text-primary-600 font-semibold hover:underline"
              >
                Clear search
              </button>
            )}
          </div>
        ) : (
          <div className="space-y-10">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {paginatedBooks.map((book) => (
                <BookCard
                  key={book.id}
                  book={book}
                  onView={(id) => navigate(`/books/${id}`)}
                  onDelete={deleteBook}
                />
              ))}
            </div>

            {totalPages > 1 && (
              <div className="flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-slate-200 pt-6">
                <p className="text-sm text-slate-500">
                  Showing <span className="font-semibold text-slate-900">{startIndex + 1}</span> to <span className="font-semibold text-slate-900">{Math.min(startIndex + booksPerPage, filteredBooks.length)}</span> of <span className="font-semibold text-slate-900">{filteredBooks.length}</span> books
                </p>
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="small"
                    disabled={currentPage === 1}
                    onClick={() => setCurrentPage((p) => p - 1)}
                  >
                    Previous
                  </Button>
                  <div className="flex items-center gap-1 px-4 text-sm font-medium">
                    <span className="text-primary-600">{currentPage}</span>
                    <span className="text-slate-400">/</span>
                    <span className="text-slate-600">{totalPages}</span>
                  </div>
                  <Button
                    variant="outline"
                    size="small"
                    disabled={currentPage === totalPages}
                    onClick={() => setCurrentPage((p) => p + 1)}
                  >
                    Next
                  </Button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
};

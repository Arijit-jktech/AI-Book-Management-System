/**
 * Layout Component
 */

import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuthStore } from '../store';
import { FiBook, FiHome, FiLogOut, FiUser, FiZap } from 'react-icons/fi';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isActive = (path: string) => location.pathname === path;

  const navLinkClass = (path: string) => 
    `flex items-center gap-2 px-3 py-2 rounded-md transition-colors ${
      isActive(path) 
        ? 'bg-primary-50 text-primary-600 font-medium' 
        : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
    }`;

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 font-sans">
      <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center gap-8">
              <Link to="/" className="flex items-center gap-2 group">
                <div className="p-2 bg-primary-600 rounded-lg text-white group-hover:bg-primary-700 transition-colors">
                  <FiBook size={20} />
                </div>
                <span className="text-xl font-bold tracking-tight text-slate-900">
                  Libri<span className="text-primary-600">AI</span>
                </span>
              </Link>

              <div className="hidden md:flex items-center gap-1">
                <Link to="/" className={navLinkClass('/')}>
                  <FiHome size={18} /> Home
                </Link>
                <Link to="/books" className={navLinkClass('/books')}>
                  <FiBook size={18} /> Books
                </Link>
                <Link to="/recommendations" className={navLinkClass('/recommendations')}>
                  <FiZap size={18} /> AI Recommendations
                </Link>
                {user?.role === 'admin' && (
                  <Link to="/admin" className={navLinkClass('/admin')}>
                    Admin
                  </Link>
                )}
              </div>
            </div>

            <div className="flex items-center gap-4">
              {user ? (
                <div className="flex items-center gap-4">
                  <div className="hidden sm:flex items-center gap-2 text-sm text-slate-600 px-3 py-1 bg-slate-100 rounded-full">
                    <FiUser size={14} />
                    <span className="font-medium">{user.username}</span>
                  </div>
                  <button
                    onClick={handleLogout}
                    className="p-2 text-slate-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                    title="Logout"
                  >
                    <FiLogOut size={20} />
                  </button>
                </div>
              ) : (
                <div className="flex items-center gap-3">
                  <Link to="/login" className="text-slate-600 hover:text-slate-900 px-3 py-2 text-sm font-medium">
                    Login
                  </Link>
                  <Link to="/register" className="bg-primary-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-primary-700 transition-colors">
                    Get Started
                  </Link>
                </div>
              )}
            </div>
          </div>
        </div>
      </nav>

      <main className="flex-1">
        {children}
      </main>

      <footer className="bg-white border-t border-slate-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <FiBook className="text-primary-600" />
              <span className="font-semibold text-slate-900">LibriAI</span>
            </div>
            <p className="text-sm text-slate-500">
              &copy; {new Date().getFullYear()} Intelligent Book Management System. All rights reserved.
            </p>
            <div className="flex gap-6 text-sm text-slate-500">
              <a href="#" className="hover:text-primary-600 transition-colors">Privacy</a>
              <a href="#" className="hover:text-primary-600 transition-colors">Terms</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

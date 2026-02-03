/**
 * Home Page
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store';
import { Layout, Button } from '../components';
import { FiBook, FiCpu, FiMessageCircle, FiArrowRight, FiCheckCircle } from 'react-icons/fi';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();

  return (
    <Layout>
      <div className="overflow-hidden">
        {/* Hero Section */}
        <section className="relative pt-20 pb-28 bg-white overflow-hidden">
          <div className="absolute top-0 right-0 -translate-y-1/2 translate-x-1/2 w-[600px] h-[600px] bg-primary-50 rounded-full blur-3xl opacity-50" />
          <div className="absolute bottom-0 left-0 translate-y-1/2 -translate-x-1/2 w-[400px] h-[400px] bg-secondary-50 rounded-full blur-3xl opacity-50" />
          
          <div className="page-container relative z-10">
            <div className="max-w-3xl space-y-8">
              <div className="inline-flex items-center gap-2 px-3 py-1 bg-primary-50 text-primary-600 rounded-full text-sm font-semibold border border-primary-100 animate-fade-in">
                <FiCpu className="animate-pulse" />
                <span>Next-Gen Book Intelligence</span>
              </div>
              
              <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight text-slate-900 leading-[1.1]">
                Master Your Library with <span className="text-primary-600">AI Wisdom</span>
              </h1>
              
              <p className="text-xl text-slate-600 leading-relaxed max-w-2xl">
                The intelligent book management system that doesn't just store books—it understands them. Powered by Llama3 and advanced RAG technology.
              </p>

              <div className="flex flex-wrap gap-4 pt-4">
                {user ? (
                  <>
                    <Button onClick={() => navigate('/books')} size="large" className="group">
                      Browse Collection
                      <FiArrowRight className="ml-2 group-hover:translate-x-1 transition-transform" />
                    </Button>
                    <Button onClick={() => navigate('/books/new')} variant="outline" size="large">
                      Add New Book
                    </Button>
                  </>
                ) : (
                  <>
                    <Button onClick={() => navigate('/register')} size="large" className="group">
                      Start Your Library
                      <FiArrowRight className="ml-2 group-hover:translate-x-1 transition-transform" />
                    </Button>
                    <Button onClick={() => navigate('/login')} variant="outline" size="large">
                      Sign In
                    </Button>
                  </>
                )}
              </div>

              <div className="flex items-center gap-6 pt-8 text-sm text-slate-500 font-medium">
                <span className="flex items-center gap-1.5">
                  <FiCheckCircle className="text-secondary-500" /> AI Summaries
                </span>
                <span className="flex items-center gap-1.5">
                  <FiCheckCircle className="text-secondary-500" /> Interactive Q&A
                </span>
                <span className="flex items-center gap-1.5">
                  <FiCheckCircle className="text-secondary-500" /> Smart Recommendations
                </span>
                <span className="flex items-center gap-1.5">
                  <FiCheckCircle className="text-secondary-500" /> Review and Rating
                </span>
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-24 bg-slate-50 border-t border-slate-200">
          <div className="page-container">
            <div className="text-center max-w-2xl mx-auto mb-16 space-y-4">
              <h2 className="text-3xl font-bold text-slate-900">Experience Intelligent Management</h2>
              <p className="text-slate-600 font-medium">Every tool you need to manage your personal library with the power of artificial intelligence.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              {[
                {
                  title: "Book Management",
                  desc: "Effortlessly catalog and organize your collection with a clean, intuitive interface.",
                  icon: <FiBook size={24} />,
                  color: "bg-blue-600"
                },
                {
                  title: "AI-Powered Insights",
                  desc: "Get instant summaries and complex insights from any book using the latest LLMs.",
                  icon: <FiCpu size={24} />,
                  color: "bg-primary-600"
                },
                {
                  title: "Conversational Q&A",
                  desc: "Chat with your books. Ask anything and get accurate answers using RAG technology.",
                  icon: <FiMessageCircle size={24} />,
                  color: "bg-secondary-600"
                },
                {
                  title:"Review and Rating",
                  desc:"Review and rate your books to help other users discover great books.",
                  icon: <FiMessageCircle size={24} />,
                  color: "bg-secondary-600"
                }
              ].map((f, i) => (
                <div key={i} className="card p-8 group hover:scale-[1.02] transition-transform duration-300 bg-white">
                  <div className={`w-14 h-14 ${f.color} text-white rounded-2xl flex items-center justify-center mb-6 shadow-lg shadow-blue-200 group-hover:scale-110 transition-transform duration-300`}>
                    {f.icon}
                  </div>
                  <h3 className="text-xl font-bold text-slate-900 mb-3">{f.title}</h3>
                  <p className="text-slate-600 leading-relaxed">
                    {f.desc}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    </Layout>
  );
};

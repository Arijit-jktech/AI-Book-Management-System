/**
 * Book Details Page
 */

import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useBookStore } from '../store';
import { aiService } from '../services/ai';
import { bookService } from '../services/book';
import { Layout, Button, Loading } from '../components';
import { 
  FiArrowLeft, FiBook, FiCalendar, FiHash, FiStar, 
  FiCpu, FiMessageSquare, FiSend, FiUser, FiInfo,
  FiTrendingUp
} from 'react-icons/fi';

export const BookDetailsPage: React.FC = () => {
    const { id } = useParams<{ id: string }>();
    const navigate = useNavigate();
    const { currentBook, isLoading, error, fetchBook } = useBookStore();
    
    useEffect(() => {
        if (id) {
            fetchBook(parseInt(id));
        }
    }, [id, fetchBook]);
    
    // Q&A State
    const [question, setQuestion] = useState('');
    const [answer, setAnswer] = useState<{ text: string; confidence: number } | null>(null);
    const [isAsking, setIsAsking] = useState(false);
    const [qaError, setQaError] = useState<string | null>(null);

    // Review State
    const [rating, setRating] = useState(5);
    const [reviewText, setReviewText] = useState('');
    const [isSubmittingReview, setIsSubmittingReview] = useState(false);
    const [reviewMessage, setReviewMessage] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

    const handleAskQuestion = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!question.trim()) return;

        setIsAsking(true);
        setQaError(null);
        setAnswer(null);

        try {
            const response = await aiService.askQuestion({
                question: question,
                book_id: currentBook?.id,
                top_k: 3
            });
            setAnswer({
                text: response.answer,
                confidence: response.confidence
            });
        } catch (err: any) {
            setQaError(err.message || "Failed to get answer");
        } finally {
            setIsAsking(false);
        }
    };

    const handleSubmitReview = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!currentBook) return;

        setIsSubmittingReview(true);
        try {
            await bookService.createReview(currentBook.id, rating, reviewText);
            setReviewMessage({ text: "Review submitted! The consensus will update shortly.", type: 'success' });
            setReviewText('');
        } catch (err: any) {
            setReviewMessage({ text: "Failed to submit review: " + err.message, type: 'error' });
        } finally {
            setIsSubmittingReview(false);
        }
    };

    if (isLoading) return <Layout><Loading message="Consulting the library archives..." /></Layout>;
    
    if (error || !currentBook) return (
      <Layout>
        <div className="page-container flex flex-col items-center justify-center min-h-[60vh] text-center space-y-6">
          <div className="w-20 h-20 bg-red-50 text-red-500 rounded-full flex items-center justify-center">
            <FiInfo size={40} />
          </div>
          <div className="space-y-2">
            <h2 className="text-2xl font-bold text-slate-900">{error || "Book not found"}</h2>
            <p className="text-slate-500 max-w-md">We couldn't find the book you're looking for. It may have been moved or doesn't exist.</p>
          </div>
          <Button onClick={() => navigate('/books')} variant="outline">
            <FiArrowLeft className="mr-2" /> Back to Collection
          </Button>
        </div>
      </Layout>
    );

    return (
        <Layout>
            <div className="page-container space-y-8 pb-20">
                <div className="flex items-center gap-4">
                    <button 
                        onClick={() => navigate('/books')}
                        className="p-2 text-slate-400 hover:text-primary-600 hover:bg-white rounded-lg transition-all border border-transparent hover:border-slate-100"
                    >
                        <FiArrowLeft size={20} />
                    </button>
                    <nav className="text-sm font-medium text-slate-500">
                        <span className="hover:text-primary-600 cursor-pointer" onClick={() => navigate('/books')}>Library</span>
                        <span className="mx-2">/</span>
                        <span className="text-slate-900">Book Details</span>
                    </nav>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                    {/* Main Sidebar */}
                    <div className="space-y-8 order-2 lg:order-1">
                        <div className="card p-6 space-y-6 bg-white">
                            <div className="flex items-center gap-4 border-b border-slate-100 pb-4">
                                <div className="p-3 bg-primary-50 text-primary-600 rounded-xl">
                                    <FiBook size={24} />
                                </div>
                                <div>
                                    <h3 className="font-bold text-slate-900">Metadata</h3>
                                    <p className="text-xs text-slate-500 uppercase font-bold tracking-wider">Publication Details</p>
                                </div>
                            </div>

                            <div className="space-y-4">
                                <div className="flex items-center justify-between text-sm">
                                    <span className="flex items-center gap-2 text-slate-500"><FiUser size={14} /> Author</span>
                                    <span className="font-bold text-slate-900 underline decoration-primary-200 underline-offset-4">{currentBook.author}</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                    <span className="flex items-center gap-2 text-slate-500"><FiCalendar size={14} /> Published</span>
                                    <span className="font-bold text-slate-900">{currentBook.year_published}</span>
                                </div>
                                <div className="flex items-center justify-between text-sm">
                                    <span className="flex items-center gap-2 text-slate-500"><FiHash size={14} /> ISBN</span>
                                    <span className="font-mono text-slate-600">{currentBook.isbn}</span>
                                </div>
                                <div className="flex items-center justify-between text-sm pt-4 border-t border-slate-50">
                                    <span className="flex items-center gap-2 text-slate-500"><FiStar size={14} /> Rating</span>
                                    <div className="flex items-center gap-1.5 px-2 py-0.5 bg-amber-50 text-amber-600 rounded-md font-bold text-xs border border-amber-100">
                                        <FiStar size={10} fill="currentColor" />
                                        {currentBook.average_rating ? currentBook.average_rating.toFixed(1) : 'N/A'}
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="card p-6 space-y-6">
                            <div className="flex items-center gap-4">
                                <div className="p-3 bg-secondary-50 text-secondary-600 rounded-xl">
                                    <FiTrendingUp size={24} />
                                </div>
                                <div>
                                    <h3 className="font-bold text-slate-900 text-lg">Community Feedback</h3>
                                </div>
                            </div>
                            
                            <div className="bg-slate-50 rounded-xl p-4 border border-slate-100">
                                {currentBook.rolling_consensus ? (
                                    <p className="text-sm text-slate-700 italic leading-relaxed">
                                        "{currentBook.rolling_consensus}"
                                    </p>
                                ) : (
                                    <p className="text-sm text-slate-500 italic">No consensus available yet. Share your thoughts below!</p>
                                )}
                            </div>

                            <div className="space-y-4">
                                <h4 className="text-sm font-bold text-slate-900">Write a Review</h4>
                                <form onSubmit={handleSubmitReview} className="space-y-4">
                                    <div className="flex items-center gap-4">
                                        <label className="text-xs font-bold text-slate-500 uppercase tracking-widest">Score</label>
                                        <div className="flex gap-1">
                                            {[1, 2, 3, 4, 5].map((s) => (
                                                <button
                                                    key={s}
                                                    type="button"
                                                    onClick={() => setRating(s)}
                                                    className={`w-8 h-8 rounded-lg flex items-center justify-center transition-all ${
                                                        rating >= s ? 'bg-amber-100 text-amber-600' : 'bg-slate-100 text-slate-400 opacity-50'
                                                    }`}
                                                >
                                                    <FiStar size={14} fill={rating >= s ? "currentColor" : "none"} />
                                                </button>
                                            ))}
                                        </div>
                                    </div>
                                    <textarea
                                        value={reviewText}
                                        onChange={(e) => setReviewText(e.target.value)}
                                        placeholder="What did you think of this book?"
                                        className="w-full p-4 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-secondary-500 focus:bg-white outline-none min-h-[100px] transition-all"
                                    />
                                    <Button type="submit" variant="secondary" className="w-full" loading={isSubmittingReview}>
                                        Submit Review
                                    </Button>
                                    {reviewMessage && (
                                        <p className={`text-xs font-medium text-center ${reviewMessage.type === 'success' ? 'text-green-600' : 'text-red-600'}`}>
                                            {reviewMessage.text}
                                        </p>
                                    )}
                                </form>
                            </div>
                        </div>
                    </div>

                    {/* Main Content Area */}
                    <div className="lg:col-span-2 space-y-8 order-1 lg:order-2">
                        <div className="space-y-2">
                            <h1 className="text-4xl md:text-5xl font-extrabold text-slate-900 tracking-tight leading-tight">
                                {currentBook.title}
                            </h1>
                            <div className="flex flex-wrap gap-2 pt-2">
                                {currentBook.genre && (
                                    <span className="px-3 py-1 bg-white border border-slate-200 text-slate-600 text-xs font-bold uppercase tracking-wider rounded-full shadow-sm">
                                        {currentBook.genre}
                                    </span>
                                )}
                            </div>
                        </div>

                        <div className="card p-8 bg-white border border-slate-100">
                            <h3 className="text-xl font-bold text-slate-900 mb-4 flex items-center gap-2">
                                <FiInfo className="text-primary-500" /> Description
                            </h3>
                            <p className="text-slate-600 leading-relaxed text-lg">
                                {currentBook.description || "No description available for this volume."}
                            </p>
                        </div>

                        {/* AI Summary Section */}
                        <div className="card overflow-hidden border-none shadow-xl shadow-primary-100/20">
                            <div className="bg-primary-600 px-8 py-4 flex items-center justify-between">
                                <div className="flex items-center gap-3 text-white">
                                    <FiCpu className="animate-pulse" />
                                    <h2 className="font-bold text-lg">AI Generated Summary</h2>
                                </div>
                                <span className="bg-primary-500/50 text-[10px] text-white px-2 py-1 rounded font-bold uppercase tracking-widest">Llama3 Powered</span>
                            </div>
                            <div className="p-8 bg-white">
                                {currentBook.summary ? (
                                    <p className="text-slate-700 leading-relaxed text-lg font-medium">
                                        {currentBook.summary}
                                    </p>
                                ) : (
                                    <div className="flex flex-col items-center py-6 text-slate-400 space-y-3">
                                        <Loading />
                                        <p className="font-medium animate-pulse">Our AI is analyzing the text...</p>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Q&A Section */}
                        <div className="card bg-white p-8 border border-slate-100 shadow-lg">
                            <div className="flex items-center gap-3 mb-6">
                                <div className="p-2 bg-secondary-50 text-secondary-600 rounded-lg">
                                    <FiMessageSquare size={20} />
                                </div>
                                <h2 className="text-xl font-bold text-slate-900">Interactive Q&A</h2>
                            </div>
                            
                            <form onSubmit={handleAskQuestion} className="space-y-4">
                                <div className="flex flex-col sm:flex-row gap-3">
                                    <div className="flex-1">
                                        <input 
                                            value={question}
                                            onChange={(e) => setQuestion(e.target.value)}
                                            placeholder="Ask a specific question about the book's content..."
                                            className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-primary-500 focus:bg-white outline-none transition-all shadow-inner"
                                        />
                                    </div>
                                    <Button type="submit" variant="primary" loading={isAsking} disabled={!question.trim()} className="px-8 flex items-center gap-2">
                                        Ask AI <FiSend />
                                    </Button>
                                </div>
                                <p className="text-xs text-slate-400">Our RAG engine will search the book's contents to provide an accurate answer.</p>
                            </form>

                            {qaError && (
                                <div className="mt-6 p-4 bg-red-50 border border-red-100 text-red-600 rounded-xl text-sm font-medium">
                                    {qaError}
                                </div>
                            )}

                            {answer && (
                                <div className="mt-8 space-y-4 animate-fade-in">
                                    <div className="bg-slate-50 rounded-2xl p-6 border border-slate-100 relative">
                                        <div className="absolute -top-3 left-6 px-3 py-1 bg-white border border-slate-100 rounded-full text-[10px] font-bold text-primary-600 uppercase tracking-widest">AI Response</div>
                                        <p className="text-slate-800 text-lg leading-relaxed">{answer.text}</p>
                                        <div className="mt-4 pt-4 border-t border-slate-200 flex items-center justify-between">
                                            <div className="flex items-center gap-2">
                                                <div className="w-full h-1.5 w-24 bg-slate-200 rounded-full overflow-hidden">
                                                    <div className="h-full bg-secondary-500 rounded-full" style={{ width: `${answer.confidence * 100}%` }} />
                                                </div>
                                                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                                                    Confidence: {(answer.confidence * 100).toFixed(0)}%
                                                </span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </Layout>
    );
};

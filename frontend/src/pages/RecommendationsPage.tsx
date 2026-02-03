/**
 * Recommendations Page
 */

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { bookService } from '../services/book';
import { Layout, Button, Loading, Input } from '../components';
import type { Book, UserPreference } from '../types';

export const RecommendationsPage: React.FC = () => {
    const navigate = useNavigate();
    const [recommendations, setRecommendations] = useState<Book[]>([]);
    const [preferences, setPreferences] = useState<UserPreference | null>(null);
    const [loading, setLoading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [showForm, setShowForm] = useState(false);

    // Form State
    const [formData, setFormData] = useState({
        favorite_genres: '',
        favorite_authors: '',
        reading_level: 'Intermediate',
        interests: ''
    });

    const loadData = async () => {
        setLoading(true);
        try {
            const [prefs, recs] = await Promise.all([
                bookService.getUserPreferences(),
                bookService.getRecommendations()
            ]);
            setPreferences(prefs);
            setRecommendations(recs);
            
            if (prefs && prefs.id !== 0) {
                setFormData({
                    favorite_genres: prefs.favorite_genres || '',
                    favorite_authors: prefs.favorite_authors || '',
                    reading_level: prefs.reading_level || 'Intermediate',
                    interests: prefs.interests || ''
                });
            } else {
                setShowForm(true); // No prefs, show form
            }
        } catch (err: any) {
            setError(err.message || "Failed to load recommendations");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
    }, []);

    const handleSubmitPreferences = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);
        try {
            await bookService.updateUserPreferences(formData);
            await loadData(); // Reload recs
            setShowForm(false);
        } catch (err: any) {
            setError(err.message || "Failed to save preferences");
        } finally {
            setSaving(false);
        }
    };

    if (loading && !preferences) return <Layout><Loading message="Curating your library..." /></Layout>;

    return (
        <Layout>
            <div className="page-container">
                <div className="page-header">
                    <h1>Your Recommendations</h1>
                    <Button onClick={() => setShowForm(!showForm)} variant="secondary">
                        {showForm ? 'Cancel' : 'Update Preferences'}
                    </Button>
                </div>

                {error && <div className="alert alert-error">{error}</div>}

                {showForm ? (
                    <div className="card" style={{ padding: '2rem', marginBottom: '2rem' }}>
                        <h2>Update Your Preferences</h2>
                        <form onSubmit={handleSubmitPreferences}>
                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem' }}>Favorite Genres (comma separated)</label>
                                <Input 
                                    name="genres"
                                    value={formData.favorite_genres}
                                    onChange={(e) => setFormData({...formData, favorite_genres: e.target.value})}
                                    placeholder="Sci-Fi, Mystery, History"
                                    label=""
                                />
                            </div>
                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem' }}>Favorite Authors</label>
                                <Input 
                                    name="authors"
                                    value={formData.favorite_authors}
                                    onChange={(e) => setFormData({...formData, favorite_authors: e.target.value})}
                                    placeholder="Asimov, Christie"
                                    label=""
                                />
                            </div>
                            <div style={{ marginBottom: '1rem' }}>
                                <label style={{ display: 'block', marginBottom: '0.5rem' }}>Interests / Topics</label>
                                <textarea 
                                    value={formData.interests}
                                    onChange={(e) => setFormData({...formData, interests: e.target.value})}
                                    placeholder="I like learning about ancient civilizations and space travel."
                                    style={{ width: '100%', padding: '0.5rem', minHeight: '100px' }}
                                />
                            </div>
                            <Button type="submit" variant="primary" loading={saving}>
                                Save & Refresh Recommendations
                            </Button>
                        </form>
                    </div>
                ) : null}

                {recommendations.length === 0 ? (
                    <div className="text-center" style={{ padding: '3rem' }}>
                        <p>No recommendations yet. Update your preferences to get started!</p>
                        <Button onClick={() => setShowForm(true)} variant="primary">Set Preferences</Button>
                    </div>
                ) : (
                    <div className="books-grid">
                        {recommendations.map((book) => (
                            <div key={book.id} className="book-card card" onClick={() => navigate(`/books/${book.id}`)} style={{ cursor: 'pointer' }}>
                                <h3>{book.title}</h3>
                                <p className="text-muted">{book.author}</p>
                                <p className="text-sm">{book.genre}</p>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </Layout>
    );
};

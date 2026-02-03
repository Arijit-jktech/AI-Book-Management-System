/**
 * Add Book Page
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useBookStore } from '../store';
import { Layout, Input, Button } from '../components';
import { FiUploadCloud, FiArrowLeft, FiPlus } from 'react-icons/fi';

export const AddBookPage: React.FC = () => {
    const navigate = useNavigate();
    const { createBook, isLoading, error: storeError } = useBookStore();

    const [formData, setFormData] = useState({
        title: '',
        author: '',
        description: '',
        publication_year: new Date().getFullYear(),
        isbn: '',
    });
    
    const [file, setFile] = useState<File | null>(null);
    const [formErrors, setFormErrors] = useState<{ [key: string]: string }>({});

    const handleChange = (
        e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
    ) => {
        const { name, value } = e.target;
        setFormData((prev) => ({
            ...prev,
            [name]: name === 'publication_year' ? parseInt(value) || 0 : value,
        }));
        if (formErrors[name]) {
            setFormErrors((prev) => {
                const newErrors = { ...prev };
                delete newErrors[name];
                return newErrors;
            });
        }
    };

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
            if (formErrors.file) {
                 setFormErrors(prev => {
                     const newErr = {...prev};
                     delete newErr.file;
                     return newErr;
                 });
            }
        }
    };

    const validate = () => {
        const errors: { [key: string]: string } = {};
        if (!formData.title.trim()) errors.title = 'Title is required';
        if (!formData.author.trim()) errors.author = 'Author is required';
        if (!formData.isbn.trim()) errors.isbn = 'ISBN is required';
        if (!file) errors.file = "Book file (PDF) is required";
        if (formData.publication_year < 1000 || formData.publication_year > new Date().getFullYear() + 1) {
            errors.publication_year = 'Invalid publication year';
        }
        return errors;
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        const errors = validate();
        if (Object.keys(errors).length > 0) {
            setFormErrors(errors);
            return;
        }

        try {
            const data = new FormData();
            data.append("title", formData.title);
            data.append("author", formData.author);
            data.append("isbn", formData.isbn);
            data.append("publication_year", formData.publication_year.toString());
            data.append("description", formData.description);
            if (file) {
                data.append("file", file);
            }

            await createBook(data);
            navigate('/books');
        } catch (err) {
            // Error is handled by store
        }
    };

    return (
        <Layout>
            <div className="page-container max-w-2xl py-12 space-y-8">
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
                        <span className="text-slate-900">Add New Book</span>
                    </nav>
                </div>

                <div className="space-y-2">
                    <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Add to Collection</h1>
                    <p className="text-slate-500 font-medium">Upload a PDF and let our AI analyze it for your library.</p>
                </div>

                {storeError && (
                    <div className="p-4 bg-red-50 border border-red-100 text-red-600 rounded-xl text-sm font-medium animate-shake">
                        {storeError}
                    </div>
                )}

                <form onSubmit={handleSubmit} className="card p-8 bg-white space-y-6">
                    <div className="space-y-6">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <Input
                                label="Title"
                                name="title"
                                value={formData.title}
                                onChange={handleChange}
                                error={formErrors.title}
                                placeholder="The Great Gatsby"
                                autoFocus
                            />

                            <Input
                                label="Author"
                                name="author"
                                value={formData.author}
                                onChange={handleChange}
                                error={formErrors.author}
                                placeholder="F. Scott Fitzgerald"
                            />

                            <Input
                                label="ISBN"
                                name="isbn"
                                value={formData.isbn}
                                onChange={handleChange}
                                error={formErrors.isbn}
                                placeholder="978-3-16-148410-0"
                            />

                            <Input
                                label="Publication Year"
                                name="publication_year"
                                type="number"
                                value={formData.publication_year}
                                onChange={handleChange}
                                error={formErrors.publication_year}
                            />
                        </div>

                        <div className="space-y-1.5">
                            <label className="block text-sm font-medium text-slate-700">Description</label>
                            <textarea
                                className={`input min-h-[120px] transition-all ${
                                    formErrors.description ? 'border-red-500 focus:ring-red-500' : 'border-slate-300 focus:ring-primary-500'
                                }`}
                                name="description"
                                value={formData.description}
                                onChange={handleChange}
                                placeholder="A brief overview of the book's themes and plot..."
                            />
                        </div>

                        <div className="space-y-1.5">
                            <label className="block text-sm font-medium text-slate-700 text">Book Content (PDF)</label>
                            <div className={`relative border-2 border-dashed rounded-xl p-8 transition-all group ${
                                file ? 'border-secondary-300 bg-secondary-50/30' : 'border-slate-200 hover:border-primary-300 hover:bg-slate-50'
                            }`}>
                                <input 
                                    type="file" 
                                    accept=".pdf" 
                                    onChange={handleFileChange}
                                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                                />
                                <div className="flex flex-col items-center justify-center space-y-3 text-center">
                                    <div className={`p-3 rounded-full transition-colors ${
                                        file ? 'bg-secondary-100 text-secondary-600' : 'bg-slate-100 text-slate-400 group-hover:bg-primary-100 group-hover:text-primary-600'
                                    }`}>
                                        <FiUploadCloud size={32} />
                                    </div>
                                    <div className="space-y-1">
                                        <p className="text-sm font-bold text-slate-900">
                                            {file ? file.name : "Click or drag to upload"}
                                        </p>
                                        <p className="text-xs text-slate-500 font-medium">
                                            {file ? `${(file.size / (1024 * 1024)).toFixed(2)} MB` : "Only PDF files are supported"}
                                        </p>
                                    </div>
                                </div>
                            </div>
                            {formErrors.file && <p className="text-xs font-medium text-red-600 mt-1">{formErrors.file}</p>}
                        </div>
                    </div>

                    <div className="pt-6 border-t border-slate-100 flex items-center justify-end gap-4">
                        <Button
                            type="button"
                            variant="outline"
                            onClick={() => navigate('/books')}
                            disabled={isLoading}
                        >
                            Cancel
                        </Button>
                        <Button type="submit" variant="primary" loading={isLoading} className="px-8 flex items-center gap-2">
                             Create Book <FiPlus />
                        </Button>
                    </div>
                </form>
            </div>
        </Layout>
    );
};

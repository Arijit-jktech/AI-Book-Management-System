# AI Book Management System

An intelligent book management system that leverages RAG (Retrieval-Augmented Generation) and Llama 3 to provide advanced search, analysis, and management capabilities for your digital library.

## Features

- **Intelligent Search**: Find books and information using natural language queries.
- **RAG Integration**: Leverages Retrieval-Augmented Generation for context-aware responses.
- **Full-Stack Application**: Robust FastAPI backend with a modern React/Vite frontend.
- **Review System**: Manage and analyze book reviews using AI.
- **PDF Support**: Process and extract information from PDF books.

## Project Structure

```text
.
├── backend/            # FastAPI Backend
│   ├── app/            # Application logic
│   ├── tests/          # Unit and integration tests
│   └── main.py         # Entry point
├── frontend/           # React + Vite Frontend
│   ├── src/            # Component and application code
│   └── vite.config.ts  # Vite configuration
└── sample-books/       # Sample data for testing
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js & npm
- (Optional) Docker

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.text
   ```
4. Run the application:
   ```bash
   python main.py
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, Llama3, LangChain, FAISS, OpenAI.
- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Zustand.
- **Database**: PostgreSQL (via asyncpg), Redis (for caching).

## License

MIT

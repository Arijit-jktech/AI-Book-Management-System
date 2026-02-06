# AI Book Management System - Backend

The backend of the AI Book Management System is built with **FastAPI**, providing a robust and high-performance API for book management and RAG-based (Retrieval-Augmented Generation) AI features.

## Tech Stack

- **Framework**: FastAPI
- **Language**: Python 3.11+
- **Database**: PostgreSQL with SQLAlchemy (Asyncpg)
- **AI/LLM**: Llama3 (via OpenRouter), Sentence-Transformers (for local embeddings)
- **Testing**: Pytest

## Features

- **Book Management**: CRUD operations for books and reviews.
- **RAG-based QA**: Ask questions about specific books using AI.
- **AI Summarization**: Automatic generation of book summaries.
- **Ingestion Service**: Processes uploaded PDF books and indexes them for search/QA.
- **Authentication**: JWT-based secure authentication.

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL

### Installation

1. **Create a virtual environment**:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.text
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and fill in your details:
   ```bash
   cp .env.example .env
   ```

### Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Testing

Run unit tests using pytest:

```bash
pytest tests/unit
```

## Docker

Build and run the backend individually:

```bash
docker build -t ai-book-backend .
docker run -p 8000:8000 ai-book-backend
```

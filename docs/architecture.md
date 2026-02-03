# System Architecture

The AI Book Management System is a full-stack application designed to manage a digital library with intelligent search and analysis capabilities using RAG (Retrieval-Augmented Generation).

## High-Level Overview

```mermaid
graph TD
    User((User))
    Frontend[React Frontend]
    Backend[FastAPI Backend]
    DB[(PostgreSQL)]
    VectorStore[(FAISS Vector Store)]
    LLM[Llama 3 / OpenAI]

    User <--> Frontend
    Frontend <--> Backend
    Backend <--> DB
    Backend <--> VectorStore
    Backend <--> LLM
```

## Backend Architecture

The backend is built with **FastAPI**, providing a high-performance, asynchronous API layer.

### Core Components

- **API Layer**: Handles incoming HTTP requests and routes them to the appropriate services. Uses Pydantic for request/response validation.
- **Service Layer**: Contains the business logic for book management, reviews, and AI interactions.
- **Data Access Layer**: Uses **SQLAlchemy** (async) for interacting with the relational database (PostgreSQL).
- **RAG Engine**:
  - **LangChain**: Orchestrates the interaction between the data, embeddings, and the LLM.
  - **FAISS**: A library for efficient similarity search and clustering of dense vectors, used to store and retrieve book content representations.
  - **Llama 3 / OpenAI**: The Large Language Model used for generating intelligent responses and summaries.

### Directory Structure

- `app/api/`: API endpoints and routing.
- `app/services/`: Business logic implementations.
- `app/models/`: SQLAlchemy database models.
- `app/schemas/`: Pydantic data schemas.
- `app/core/`: Configuration and security (JWT, etc.).

## Frontend Architecture

The frontend is a modern SPA built with **React** and **Vite**.

### Core Technologies

- **Vite**: Next-generation frontend tooling for fast development and builds.
- **Zustand**: A small, fast, and scalable bearbones state-management solution.
- **Tailwind CSS**: A utility-first CSS framework for rapid UI development.
- **React Router**: For client-side routing.
- **Axios**: For making asynchronous requests to the backend API.

### Key Modules

- `src/components/`: Reusable UI components (Buttons, Inputs, Cards).
- `src/pages/`: Individual page views (BooksList, BookDetails, etc.).
- `src/store/`: Zustand state stores for global application state.
- `src/services/`: API client abstractions.
- `src/types/`: TypeScript interface and type definitions.

## Data Flow

1. **User Request**: The user interacts with the React frontend (e.g., searches for a book).
2. **API Call**: The frontend makes an asynchronous request to the FastAPI backend.
3. **Processing**: The backend receives the request, validates it, and performs necessary logic (e.g., querying the database or the vector store).
4. **AI Generation**: For RAG-based queries, the backend retrieves relevant context from FAISS and sends it along with the query to the LLM.
5. **Response**: The backend returns a JSON response to the frontend.
6. **UI Update**: The frontend updates the display based on the received data.

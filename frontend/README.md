# AI Book Management System - Frontend

The frontend of the AI Book Management System is a modern, responsive web application built with **React** and **Tailwind CSS v4**, designed for a seamless book management and AI-interaction experience.

## Tech Stack

- **Framework**: React 19 (Vite)
- **Styling**: Tailwind CSS v4
- **State Management**: Zustand
- **Routing**: React Router 7
- **API Client**: Axios
- **Testing**: Vitest, React Testing Library

## Features

- **Dashboard**: Overview of your library and AI recommendations.
- **Book Explorer**: List, filter, and manage your book collection.
- **AI Assistant**: Interact with Llama3 to ask questions about your books.
- **Dynamic Forms**: Clean, professional UI for adding and editing books.
- **Protected Routes**: Secure authentication flow for user access.

## Getting Started

### Prerequisites

- Node.js 20+
- npm

### Installation

1. **Install dependencies**:

   ```bash
   npm install
   ```

2. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and set your API URL:
   ```bash
   cp .env.example .env
   ```

### Running the Application

Start the development server:

```bash
npm run dev
```

The application will be available at [http://localhost:5173](http://localhost:5173).

## Building for Production

To create a production build:

```bash
npm run build
```

## Testing

Run unit tests using Vitest:

```bash
npx vitest run -c vitest.config.ts
```

## Docker

Build and run the frontend individually via Nginx:

```bash
docker build -t ai-book-frontend .
docker run -p 8080:80 ai-book-frontend
```

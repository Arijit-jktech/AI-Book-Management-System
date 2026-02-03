"""API module initialization."""

from app.api.routes import ai, auth, books

__all__ = ["auth", "books", "ai"]

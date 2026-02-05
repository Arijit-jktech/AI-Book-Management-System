"""
Unit tests for review service.
"""

from unittest.mock import AsyncMock, patch
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import Review, User, Book
from app.schemas import ReviewCreate, UserCreate, BookCreate
from app.services.user_service import UserService
from app.services.book_service import BookService
from app.services.review_service import ReviewService

@pytest.mark.asyncio
async def test_create_review_success(
    test_db: AsyncSession, sample_user_data: dict, sample_book_data: dict
):
    """Test successful review creation with sentiment analysis."""
    # Setup: Create user and book
    user = await UserService.create_user(test_db, UserCreate(**sample_user_data))
    book = await BookService.create_book(test_db, user.id, BookCreate(**sample_book_data))
    
    review_data = ReviewCreate(rating=5, review_text="Excellent read!")
    
    with patch("app.services.review_service.llama_service.analyze_sentiment", new_callable=AsyncMock) as mock_sentiment:
        mock_sentiment.return_value = 0.9
        
        review = await ReviewService.create_review(test_db, user.id, book.id, review_data)
        
        assert review.rating == 5
        assert review.sentiment_score == 0.9
        assert review.review_text == "Excellent read!"
        assert review.user_id == user.id
        assert review.book_id == book.id

@pytest.mark.asyncio
async def test_update_book_consensus_success(
    test_db: AsyncSession, sample_user_data: dict, sample_book_data: dict
):
    """Test updating book consensus."""
    # Setup
    user = await UserService.create_user(test_db, UserCreate(**sample_user_data))
    book = await BookService.create_book(test_db, user.id, BookCreate(**sample_book_data))
    
    # Add some reviews
    for i in range(3):
        review = Review(
            user_id=user.id,
            book_id=book.id,
            rating=4,
            review_text=f"Review {i}",
            sentiment_score=0.5
        )
        test_db.add(review)
    await test_db.commit()
    
    # Mock llama_service and DB session in background task
    with patch("app.services.review_service.llama_service.generate_consensus", new_callable=AsyncMock) as mock_consensus, \
         patch("app.core.database.AsyncSessionLocal") as mock_session_local:
        
        mock_consensus.return_value = "This is the generated consensus."
        
        # Make mock_session_local return the test_db context manager
        mock_session_local.return_value.__aenter__.return_value = test_db
        
        await ReviewService.update_book_consensus(book.id)
        
        # Verify book was updated
        updated_book = await test_db.get(Book, book.id)
        assert updated_book.rolling_consensus == "This is the generated consensus."
        mock_consensus.assert_called_once()

@pytest.mark.asyncio
async def test_update_book_consensus_no_reviews(test_db):
    """Test consensus update when no reviews exist."""
    with patch("app.services.review_service.llama_service.generate_consensus") as mock_consensus:
        await ReviewService.update_book_consensus(999) # Non-existent book/no reviews
        mock_consensus.assert_not_called()

"""
Review Service

Handles review submission, analysis, and consensus generation.
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.models.database import Review, Book
from app.schemas import ReviewCreate
from app.services.llama_service import llama_service
from app.core.logging import get_logger

logger = get_logger(__name__)

class ReviewService:
    @staticmethod
    async def create_review(
        db: AsyncSession, user_id: int, book_id: int, review_data: ReviewCreate
    ) -> Review:
        """
        Create a new review and trigger analysis.
        """
        # 1. Analyze Sentiment
        sentiment_score = 0.0
        if review_data.review_text:
            sentiment_score = await llama_service.analyze_sentiment(review_data.review_text)

        # 2. Save Review
        review = Review(
            user_id=user_id,
            book_id=book_id,
            rating=review_data.rating,
            review_text=review_data.review_text,
            sentiment_score=sentiment_score
        )
        db.add(review)
        await db.commit()
        
        # Refetch with user relationship loaded to avoid lazy-load errors during serialization
        result = await db.execute(
            select(Review)
            .where(Review.id == review.id)
            .options(selectinload(Review.user))
        )
        return result.scalar_one()

    @staticmethod
    async def update_book_consensus(book_id: int):
        """
        Update the rolling consensus for a book based on all reviews.
        This should be called as a background task.
        """
        from app.core.database import AsyncSessionLocal
        
        async with AsyncSessionLocal() as db:
            try:
                # Fetch all reviews for the book
                result = await db.execute(select(Review).where(Review.book_id == book_id))
                reviews = result.scalars().all()
                
                if not reviews:
                    return

                # Compile review texts
                review_texts = [r.review_text for r in reviews if r.review_text]
                if not review_texts:
                    return

                # Generate Consensus
                # For long lists, we might need to chunk or summarize previous consensus + new review.
                # MVP: Concatenate last 20 reviews
                joined_reviews = "\n---\n".join(review_texts[-20:])
                
                consensus = await llama_service.generate_consensus(joined_reviews)
                
                # Update Book
                book = await db.get(Book, book_id)
                if book:
                    book.rolling_consensus = consensus
                    await db.commit()
                    logger.info(f"Updated consensus for book {book_id}")
                    
            except Exception as e:
                logger.error(f"Failed to update consensus for book {book_id}: {str(e)}")

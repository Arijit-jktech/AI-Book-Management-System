"""
Recommendation Service

Handles user preferences and generating book recommendations.
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.database import UserPreference, Book, Document
from app.schemas import UserPreferenceCreate, UserPreferenceUpdate
from app.services.llama_service import llama_service
from app.core.logging import get_logger

logger = get_logger(__name__)

class RecommendationService:
    @staticmethod
    async def get_user_preferences(db: AsyncSession, user_id: int) -> Optional[UserPreference]:
        result = await db.execute(select(UserPreference).where(UserPreference.user_id == user_id))
        return result.scalars().first()

    @staticmethod
    async def create_or_update_preferences(
        db: AsyncSession, user_id: int, pref_data: UserPreferenceCreate
    ) -> UserPreference:
        preferences = await RecommendationService.get_user_preferences(db, user_id)
        
        if preferences:
            # Update
            for key, value in pref_data.dict(exclude_unset=True).items():
                setattr(preferences, key, value)
        else:
            # Create
            preferences = UserPreference(user_id=user_id, **pref_data.dict())
            db.add(preferences)
        
        await db.commit()
        await db.refresh(preferences)
        return preferences

    @staticmethod
    async def get_recommendations(db: AsyncSession, user_id: int) -> List[Book]:
        """
        Generate recommendations based on user preferences using Llama3.
        """
        preferences = await RecommendationService.get_user_preferences(db, user_id)
        if not preferences:
            return []

        # 1. Fetch available books (Metadata only)
        result = await db.execute(select(Book))
        books = result.scalars().all()
        
        if not books:
            return []

        # 2. Construct Prompt for Llama3
        books_str = "\n".join([f"ID: {b.id}, Title: {b.title}, Author: {b.author}, Genre: {b.genre}" for b in books])
        
        preferences_str = f"""
        Genres: {preferences.favorite_genres}
        Authors: {preferences.favorite_authors}
        Reading Level: {preferences.reading_level}
        Interests: {preferences.interests}
        """

        # 3. Call Llama Service (New Method required or misuse generate_answer)
        # We will use a new specific method or generate_answer with a crafted prompt.
        # Let's add generate_recommendations to LlamaService if not already there, 
        # OR use the one I saw earlier in the file view (wait, I saw generate_recommendations in llama_service.py in Step 166 logs? No, I added it in my thought process but check file).
        # Actually, let's look at llama_service.py again. I only added analyze_sentiment and generate_consensus.
        # I need to add generate_recommendations_from_list.

        recommended_ids = await llama_service.get_recommendations_from_list(preferences_str, books_str)

        # 4. Filter books
        recommended_books = [b for b in books if b.id in recommended_ids]
        return recommended_books

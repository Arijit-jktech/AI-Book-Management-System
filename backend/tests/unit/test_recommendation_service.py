"""
Unit tests for recommendation service.
"""

from unittest.mock import AsyncMock, patch
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import User, Book, UserPreference
from app.schemas import UserCreate, BookCreate, UserPreferenceCreate
from app.services.user_service import UserService
from app.services.book_service import BookService
from app.services.recommendation_service import RecommendationService

@pytest.mark.asyncio
async def test_get_user_preferences_empty(test_db: AsyncSession):
    """Test fetching preferences when none exist."""
    prefs = await RecommendationService.get_user_preferences(test_db, 1)
    assert prefs is None

@pytest.mark.asyncio
async def test_create_or_update_preferences_new(test_db: AsyncSession):
    """Test creating new user preferences."""
    pref_data = UserPreferenceCreate(
        favorite_genres="Sci-Fi, Mystery",
        favorite_authors="Isaac Asimov",
        reading_level="Intermediate",
        interests="Space exploration"
    )
    
    prefs = await RecommendationService.create_or_update_preferences(test_db, 1, pref_data)
    
    assert prefs.user_id == 1
    assert "Sci-Fi" in prefs.favorite_genres
    assert prefs.reading_level == "Intermediate"

@pytest.mark.asyncio
async def test_create_or_update_preferences_update(test_db: AsyncSession):
    """Test updating existing user preferences."""
    user_id = 1
    # Initial create
    await RecommendationService.create_or_update_preferences(
        test_db, user_id, UserPreferenceCreate(favorite_genres="Fantasy")
    )
    
    # Update
    update_data = UserPreferenceCreate(favorite_genres="Sci-Fi", reading_level="Advanced")
    updated_prefs = await RecommendationService.create_or_update_preferences(test_db, user_id, update_data)
    
    assert "Sci-Fi" in updated_prefs.favorite_genres
    assert updated_prefs.reading_level == "Advanced"

@pytest.mark.asyncio
async def test_get_recommendations_success(
    test_db: AsyncSession, sample_user_data: dict, sample_book_data: dict
):
    """Test fetching book recommendations using AI."""
    # Setup: User with preferences and some books
    user = await UserService.create_user(test_db, UserCreate(**sample_user_data))
    await RecommendationService.create_or_update_preferences(
        test_db, user.id, UserPreferenceCreate(favorite_genres="Fiction")
    )
    
    book1 = await BookService.create_book(test_db, user.id, BookCreate(**sample_book_data))
    book2_data = sample_book_data.copy()
    book2_data["title"] = "Another Book"
    book2 = await BookService.create_book(test_db, user.id, BookCreate(**book2_data))
    
    with patch("app.services.recommendation_service.llama_service.get_recommendations_from_list", new_callable=AsyncMock) as mock_rec:
        # Mocking that AI recommends only the first book
        mock_rec.return_value = [book1.id]
        
        recommendations = await RecommendationService.get_recommendations(test_db, user.id)
        
        assert len(recommendations) == 1
        assert recommendations[0].id == book1.id
        mock_rec.assert_called_once()

@pytest.mark.asyncio
async def test_get_recommendations_no_prefs(test_db: AsyncSession):
    """Test recommendations when user has no preferences."""
    recs = await RecommendationService.get_recommendations(test_db, 1)
    assert recs == []

@pytest.mark.asyncio
async def test_get_recommendations_no_books(test_db: AsyncSession):
    """Test recommendations when no books exist in DB."""
    # Create user with prefs
    await RecommendationService.create_or_update_preferences(test_db, 1, UserPreferenceCreate(favorite_genres=["Fiction"]))
    
    recs = await RecommendationService.get_recommendations(test_db, 1)
    assert recs == []

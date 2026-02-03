"""
Recommendation Routes

Handles endpoints for fetching book recommendations and managing user preferences.
"""

from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.schemas import BookResponse, UserPreferenceCreate, UserPreferenceResponse, UserPreferenceUpdate
from app.services.recommendation_service import RecommendationService
from app.api.routes.books import get_current_user_id # Reuse or move to common

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

@router.get("", response_model=List[BookResponse])
async def get_recommendations(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
):
    """
    Get book recommendations for the current user.
    """
    try:
        recommendations = await RecommendationService.get_recommendations(db, current_user_id)
        return [BookResponse.from_orm(book) for book in recommendations]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch recommendations: {str(e)}")

@router.get("/preferences", response_model=UserPreferenceResponse)
async def get_preferences(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
):
    """
    Get current user's preferences.
    """
    preferences = await RecommendationService.get_user_preferences(db, current_user_id)
    if not preferences:
        raise HTTPException(status_code=404, detail="Preferences not found")
    return UserPreferenceResponse.from_orm(preferences)

@router.put("/preferences", response_model=UserPreferenceResponse)
async def update_preferences(
    pref_data: UserPreferenceCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
):
    """
    Create or update user preferences.
    """
    try:
        preferences = await RecommendationService.create_or_update_preferences(db, current_user_id, pref_data)
        return UserPreferenceResponse.from_orm(preferences)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update preferences: {str(e)}")

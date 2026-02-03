"""

Book Routes

Handles book management endpoints
"""

from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.schemas import BookCreate, BookResponse, BookUpdate
from app.services import BookService
from app.utils import NotFoundError

# Review Routes
from app.schemas import ReviewCreate, ReviewResponse, BookResponseWithConsensus
from app.services.review_service import ReviewService

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.file_service import FileService
from app.models.database import Book, Document
from app.services.ingestion_service import process_book_ingestion
import os

router = APIRouter(prefix="/books", tags=["books"])


def get_current_user_id(
    # This would typically get the user from the token in production
    # For now, it's a placeholder
) -> int:
    """Get current user ID from token."""
    # In production, validate JWT token and extract user_id
    return 1


@router.post("", response_model=BookResponse)
async def create_book(
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(get_db)],
    title: str = Form(...),
    author: str = Form(...),
    isbn: str = Form(...),
    publication_year: int = Form(...),
    description: str = Form(None),
    file: UploadFile = File(...),
    owner_id: Annotated[int, Depends(get_current_user_id)] = 1,
) -> BookResponse:
    """
    Create a new book with file upload.
    """
    try:
        # Create Book record
        new_book = Book(
            title=title,
            author=author,
            isbn=isbn,
            year_published=publication_year,
            description=description,
            owner_id=owner_id
        )
        db.add(new_book)
        await db.flush() # Get ID

        # Save File
        file_ext = os.path.splitext(file.filename)[1]
        saved_filename = f"{new_book.id}_{title.replace(' ', '_')}{file_ext}"
        file_path = await FileService.save_upload_file(file, saved_filename)

        # Create Document record
        new_doc = Document(
            owner_id=owner_id,
            filename=file.filename,
            file_path=file_path,
            document_type=file_ext.strip('.'),
            file_size=file.size, 
            is_ingested=False,
            ingestion_status="pending"
        )
        db.add(new_doc)
        await db.commit()
        await db.refresh(new_book)
        await db.refresh(new_doc)

        # Trigger Background Task
        background_tasks.add_task(process_book_ingestion, new_book.id, new_doc.id)

        return BookResponse.from_orm(new_book)

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Book creation failed: {str(e)}")

@router.get("", response_model=List[BookResponse])
async def get_books(
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = 0,
    limit: int = 100,
) -> List[BookResponse]:
    """
    Get all books with pagination.

    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List[BookResponse]: List of books
    """
    try:
        books = await BookService.get_all_books(db, skip, limit)
        return [BookResponse.from_orm(book) for book in books]
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch books")
    


@router.get("/{book_id}", response_model=BookResponseWithConsensus)
async def get_book(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> BookResponseWithConsensus:
    """
    Get book by ID.
    """
    try:
        book = await BookService.get_book_by_id(db, book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return BookResponseWithConsensus.from_orm(book)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch book")


@router.post("/{book_id}/reviews", response_model=ReviewResponse)
async def create_review(
    book_id: int,
    review: ReviewCreate,
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
):
    """
    Submit a review for a book.
    """
    # Check if book exists
    # Simple check, or rely on services. optimized for speed here.
    book = await BookService.get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Create review
    new_review = await ReviewService.create_review(db, current_user_id, book_id, review)

    # Trigger consensus update in background
    background_tasks.add_task(ReviewService.update_book_consensus, book_id)

    return new_review
    


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> BookResponse:
    """
    Update book information.

    Args:
        book_id: Book ID
        book_data: Update data
        db: Database session

    Returns:
        BookResponse: Updated book data

    Raises:
        HTTPException: If update fails
    """
    try:
        book = await BookService.update_book(db, book_id, book_data)
        return BookResponse.from_orm(book)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Book update failed")
    
@router.delete("/{book_id}")
async def delete_book(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Delete a book.

    Args:
        book_id: Book ID
        db: Database session

    Returns:
        dict: Deletion confirmation

    Raises:
        HTTPException: If deletion fails
    """
    try:
        await BookService.delete_book(db, book_id)
        return {"message": "Book deleted successfully"}
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Book deletion failed")
    

@router.get("/{book_id}/summary")
async def get_book_summary(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """
    Get book summary with average rating.

    Args:
        book_id: Book ID
        db: Database session

    Returns:
        dict: Book summary with ratings

    Raises:
        HTTPException: If book not found
    """
    try:
        summary = await BookService.get_book_summary(db, book_id)
        return summary
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch summary")
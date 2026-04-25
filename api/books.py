from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status

from models.book_data import BOOKS_STORAGE
from repository.book_repository import BookRepository
from schemas.book import Book, BookCreate, BookStatus, SortField, SortOrder
from services.book_service import BookService

router = APIRouter(prefix="/books", tags=["books"])
book_service = BookService(BookRepository(BOOKS_STORAGE))


@router.get("", response_model=list[Book], status_code=status.HTTP_200_OK)
async def get_books(
    status_filter: BookStatus | None = Query(default=None, alias="status"),
    author: str | None = Query(default=None, min_length=1),
    sort_by: SortField | None = Query(default=None),
    sort_order: SortOrder = Query(default=SortOrder.asc),
) -> list[Book]:
    return await book_service.get_books(
        status_filter=status_filter,
        author_filter=author,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/{book_id}", response_model=Book, status_code=status.HTTP_200_OK)
async def get_book_by_id(
    book_id: UUID,
    status_filter: BookStatus | None = Query(default=None, alias="status"),
    author: str | None = Query(default=None, min_length=1),
) -> Book:
    book = await book_service.get_book_by_id(
        book_id=book_id,
        status_filter=status_filter,
        author_filter=author,
    )
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.post("", response_model=Book, status_code=status.HTTP_201_CREATED)
async def create_book(payload: BookCreate) -> Book:
    return await book_service.create_book(payload)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: UUID) -> Response:
    await book_service.delete_book(book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

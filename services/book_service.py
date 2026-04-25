from uuid import UUID, uuid4

from repository.book_repository import BookRepository
from schemas.book import Book, BookCreate, BookStatus, SortField, SortOrder


class BookService:
    def __init__(self, repository: BookRepository):
        self._repository = repository

    async def get_books(
        self,
        status_filter: BookStatus | None = None,
        author_filter: str | None = None,
        sort_by: SortField | None = None,
        sort_order: SortOrder = SortOrder.asc,
    ) -> list[Book]:
        books = await self._repository.list_books(
            status_filter=status_filter,
            author_filter=author_filter,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        return [Book.model_validate(book) for book in books]

    async def get_book_by_id(
        self,
        book_id: UUID,
        status_filter: BookStatus | None = None,
        author_filter: str | None = None,
    ) -> Book | None:
        book = await self._repository.get_book_by_id(book_id)
        if book is None:
            return None

        if status_filter is not None and book["status"] != status_filter.value:
            return None

        if author_filter is not None and book["author"].strip().lower() != author_filter.strip().lower():
            return None

        return Book.model_validate(book)

    async def create_book(self, payload: BookCreate) -> Book:
        new_book = payload.model_dump()
        new_book["id"] = str(uuid4())
        stored_book = await self._repository.add_book(new_book)
        return Book.model_validate(stored_book)

    async def delete_book(self, book_id: UUID) -> None:
        await self._repository.delete_book(book_id)

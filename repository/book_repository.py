from uuid import UUID

from schemas.book import BookStatus, SortField, SortOrder


class BookRepository:
    def __init__(self, storage: list[dict]):
        self._storage = storage

    async def list_books(
        self,
        status_filter: BookStatus | None = None,
        author_filter: str | None = None,
        sort_by: SortField | None = None,
        sort_order: SortOrder = SortOrder.asc,
    ) -> list[dict]:
        books = [dict(book) for book in self._storage]

        if status_filter is not None:
            books = [book for book in books if book["status"] == status_filter.value]

        if author_filter is not None:
            normalized_author = author_filter.strip().lower()
            books = [
                book for book in books if book["author"].strip().lower() == normalized_author
            ]

        if sort_by is not None:
            reverse = sort_order == SortOrder.desc
            books.sort(key=lambda book: book[sort_by.value], reverse=reverse)

        return books

    async def get_book_by_id(self, book_id: UUID) -> dict | None:
        for book in self._storage:
            if book["id"] == str(book_id):
                return dict(book)
        return None

    async def add_book(self, book_data: dict) -> dict:
        self._storage.append(book_data)
        return dict(book_data)

    async def delete_book(self, book_id: UUID) -> None:
        for index, book in enumerate(self._storage):
            if book["id"] == str(book_id):
                self._storage.pop(index)
                break

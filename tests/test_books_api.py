from uuid import UUID

import pytest
from httpx import ASGITransport, AsyncClient

from main import app
from models.book_data import BOOKS_STORAGE


@pytest.fixture(autouse=True)
def clean_storage() -> None:
    BOOKS_STORAGE.clear()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_get_all_books_returns_empty_list() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/books")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.anyio
async def test_create_book_returns_201_and_generated_uuid() -> None:
    payload = {
        "title": "1984",
        "author": "George Orwell",
        "description": "Dystopian novel",
        "status": "available",
        "year": 1949,
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/books", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["author"] == payload["author"]
    assert body["status"] == payload["status"]
    UUID(body["id"])


@pytest.mark.anyio
async def test_get_book_by_id_returns_200() -> None:
    payload = {
        "title": "Brave New World",
        "author": "Aldous Huxley",
        "description": "Science fiction novel",
        "status": "issued",
        "year": 1932,
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        created = await client.post("/books", json=payload)
        created_id = created.json()["id"]
        response = await client.get(f"/books/{created_id}")

    assert response.status_code == 200
    assert response.json()["id"] == created_id


@pytest.mark.anyio
async def test_get_book_by_id_returns_404_when_missing() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/books/4ec372f4-badf-44e2-a298-57a4f4e29f16")

    assert response.status_code == 404


@pytest.mark.anyio
async def test_delete_book_is_idempotent() -> None:
    payload = {
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "description": "Fantasy novel",
        "status": "available",
        "year": 1937,
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        created = await client.post("/books", json=payload)
        created_id = created.json()["id"]

        first_delete = await client.delete(f"/books/{created_id}")
        second_delete = await client.delete(f"/books/{created_id}")
        all_books = await client.get("/books")

    assert first_delete.status_code == 204
    assert second_delete.status_code == 204
    assert all_books.json() == []


@pytest.mark.anyio
async def test_list_books_filters_and_sorts() -> None:
    items = [
        {
            "title": "Zoo",
            "author": "Author A",
            "description": "Book 1",
            "status": "available",
            "year": 2005,
        },
        {
            "title": "Alpha",
            "author": "Author A",
            "description": "Book 2",
            "status": "available",
            "year": 1999,
        },
        {
            "title": "Middle",
            "author": "Author B",
            "description": "Book 3",
            "status": "issued",
            "year": 2010,
        },
    ]

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        for item in items:
            response = await client.post("/books", json=item)
            assert response.status_code == 201

        response = await client.get(
            "/books",
            params={
                "status": "available",
                "author": "author a",
                "sort_by": "year",
                "sort_order": "desc",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert body[0]["year"] == 2005
    assert body[1]["year"] == 1999


@pytest.mark.anyio
async def test_invalid_input_returns_422() -> None:
    payload = {
        "title": "",
        "author": "Some Author",
        "description": "Invalid title",
        "status": "available",
        "year": 2020,
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/books", json=payload)

    assert response.status_code == 422

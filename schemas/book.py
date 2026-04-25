from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class BookStatus(str, Enum):
    available = "available"
    issued = "issued"


class SortField(str, Enum):
    title = "title"
    year = "year"


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=2000)
    status: BookStatus
    year: int = Field(ge=1450)

    @field_validator("year")
    @classmethod
    def validate_year(cls, value: int) -> int:
        current_year = datetime.now().year
        if value > current_year:
            raise ValueError("year cannot be in the future")
        return value


class BookCreate(BookBase):
    pass


class Book(BookBase):
    id: UUID

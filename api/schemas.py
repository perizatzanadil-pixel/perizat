"""Pydantic схемалары: API кіріс және шығыс деректерінің құрылымы."""
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Токеннің жарамдылық мерзімі, секунд")
    role: str


class RegisterIn(BaseModel):
    last_name: str = Field(min_length=1, max_length=150, examples=["Сапарова"])
    first_name: str = Field(min_length=1, max_length=150, examples=["Айгерім"])
    email: str = Field(examples=["new.student@unilib.kz"])
    student_id: str = Field(examples=["20239999"], description="6–12 цифр")
    group_name: str = Field(max_length=30, examples=["ИТ-21"])
    phone: str = Field("", examples=["+77011234567"], description="Формат: +7XXXXXXXXXX (міндетті емес)")
    password: str = Field(examples=["Stud2026!"])


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    first_name: str
    last_name: str
    role: str
    group_name: str = ""
    student_id: Optional[str] = None


class CategoryOut(BaseModel):
    id: int
    name: str
    description: str = ""
    books: int


class CopyOut(BaseModel):
    id: int
    inventory_number: str
    status: str
    status_label: str
    shelf: str = ""


class BookOut(BaseModel):
    id: int
    title: str
    authors: str
    isbn: Optional[str] = None
    publisher: str = ""
    year: int
    pages: Optional[int] = None
    language: str
    category: str
    category_id: int
    available: int
    total: int


class BookDetail(BookOut):
    description: str = ""
    copies: list[CopyOut]


class BookPage(BaseModel):
    total: int
    page: int
    pages: int
    size: int
    items: list[BookOut]


class ReservationIn(BaseModel):
    book_id: int = Field(examples=[1])
    pickup_date: date = Field(description="Алу күні: бүгіннен бастап 7 күн ішінде")


class RejectIn(BaseModel):
    reason: str = Field(min_length=5, max_length=255, examples=["Дана жөндеуге жіберілді"])


class ReservationOut(BaseModel):
    id: int
    book_id: int
    book_title: str
    reader: str
    reader_email: str
    inventory_number: str
    shelf: str = ""
    status: str
    status_label: str
    pickup_date: date
    created_at: datetime
    reject_reason: str = ""


class BorrowingOut(BaseModel):
    id: int
    book_title: str
    reader: str
    inventory_number: str
    issued_at: datetime
    due_date: date
    returned_at: Optional[datetime] = None
    is_overdue: bool


class NotificationOut(BaseModel):
    id: int
    kind: str
    message: str
    is_read: bool
    created_at: datetime


class StatsOut(BaseModel):
    reservations: int
    active: int
    conversion: float = Field(description="Шешілген брондаулардың ішінде кітап берілгендерінің үлесі, %")
    utilization: float = Field(description="Брондалған немесе оқырмандағы даналардың үлесі, %")
    overdue: int
    users: int
    by_status: dict[str, int]
    top_books: list[dict]


class Message(BaseModel):
    detail: str

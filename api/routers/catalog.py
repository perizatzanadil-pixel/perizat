"""Каталог: санаттар, кітаптарды іздеу және сүзу, кітап карточкасы."""
import math
from typing import Literal, Optional

from django.db.models import Count, Q
from fastapi import APIRouter, Depends, HTTPException, Query

from library.models import Book, Category
from library.views import books_qs

from .. import schemas
from ..deps import db_session
from ..serializers import book_out, copy_out

router = APIRouter(tags=["Каталог"], dependencies=[Depends(db_session)])


@router.get("/categories", response_model=list[schemas.CategoryOut], summary="Санаттар тізімі")
def categories():
    return [schemas.CategoryOut(id=c.pk, name=c.name, description=c.description, books=c.n)
            for c in Category.objects.annotate(n=Count("books")).order_by("name")]


@router.get("/books", response_model=schemas.BookPage, summary="Кітаптарды іздеу және сүзу")
def books(q: Optional[str] = Query(None, description="Атауы, авторы немесе ISBN"),
          category_id: Optional[int] = None,
          language: Optional[Literal["kk", "ru", "en"]] = None,
          available: bool = Query(False, description="Тек бос данасы бар кітаптар"),
          sort: Literal["title", "new", "popular"] = "title",
          page: int = Query(1, ge=1), size: int = Query(8, ge=1, le=50)):
    """Веб-каталогтағы сүзгілермен бірдей логика (library/views.py → catalog)."""
    qs = books_qs()
    if q and q.strip():
        q = q.strip()
        qs = qs.filter(Q(title__icontains=q) | Q(authors__full_name__icontains=q) | Q(isbn=q)).distinct()
    if category_id:
        qs = qs.filter(category_id=category_id)
    if language:
        qs = qs.filter(language=language)
    if available:
        qs = qs.filter(available__gt=0)
    qs = qs.order_by({"title": "title", "new": "-year", "popular": "-total"}[sort], "id")
    total = qs.count()
    pages = max(1, math.ceil(total / size))
    items = [book_out(b) for b in qs[(page - 1) * size: page * size]]
    return schemas.BookPage(total=total, page=page, pages=pages, size=size, items=items)


@router.get("/books/{book_id}", response_model=schemas.BookDetail, summary="Кітап карточкасы мен даналары",
            responses={404: {"model": schemas.Message}})
def book_detail(book_id: int):
    try:
        b = books_qs().get(pk=book_id)
    except Book.DoesNotExist:
        raise HTTPException(404, "Кітап табылмады.")
    return schemas.BookDetail(**book_out(b).model_dump(), description=b.description,
                              copies=[copy_out(c) for c in b.copies.all()])

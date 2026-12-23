"""Кітапханашы: брондауларды өңдеу, кітапты беру және қабылдау; әкімші статистикасы."""
from typing import Literal, Optional

from django.db.models import Count
from django.utils import timezone
from fastapi import APIRouter, Depends, HTTPException

from accounts.models import Role, User
from library import services
from library.models import Book, BookCopy, Borrowing, Reservation

from .. import schemas
from ..deps import require_roles
from ..serializers import borrowing_out, reservation_out

router = APIRouter(prefix="/librarian", tags=["Кітапханашы"])
librarian = require_roles(Role.LIBRARIAN)
ERR = {400: {"model": schemas.Message}, 403: {"model": schemas.Message}, 404: {"model": schemas.Message}}


def _run(fn, *args):
    try:
        return fn(*args)
    except services.ReservationError as e:
        raise HTTPException(400, str(e))
    except (Reservation.DoesNotExist, Borrowing.DoesNotExist):
        raise HTTPException(404, "Жазба табылмады.")


@router.get("/reservations", response_model=list[schemas.ReservationOut], summary="Брондаулар тізімі")
def reservations(status: Optional[Literal["pending", "confirmed", "issued", "rejected", "cancelled", "expired"]] = "pending",
                 _: User = Depends(librarian)):
    qs = Reservation.objects.select_related("book", "copy", "user")
    if status:
        qs = qs.filter(status=status)
    return [reservation_out(r) for r in qs.order_by("pickup_date", "id")[:200]]


@router.post("/reservations/{pk}/confirm", response_model=schemas.ReservationOut, summary="Брондауды растау", responses=ERR)
def confirm(pk: int, user: User = Depends(librarian)):
    return reservation_out(_run(services.confirm_reservation, user, pk))


@router.post("/reservations/{pk}/reject", response_model=schemas.ReservationOut, summary="Брондауды қабылдамау", responses=ERR)
def reject(pk: int, data: schemas.RejectIn, user: User = Depends(librarian)):
    return reservation_out(_run(services.reject_reservation, user, pk, data.reason))


@router.post("/reservations/{pk}/issue", response_model=schemas.BorrowingOut, status_code=201,
             summary="Кітапты оқырманға беру", responses=ERR)
def issue(pk: int, user: User = Depends(librarian)):
    b = _run(services.issue_book, user, pk)
    return borrowing_out(Borrowing.objects.select_related("copy__book", "user").get(pk=b.pk))


@router.get("/borrowings", response_model=list[schemas.BorrowingOut], summary="Оқырмандағы кітаптар")
def borrowings(overdue: bool = False, _: User = Depends(librarian)):
    qs = Borrowing.objects.filter(returned_at__isnull=True).select_related("copy__book", "user").order_by("due_date")
    if overdue:
        qs = qs.filter(due_date__lt=timezone.localdate())
    return [borrowing_out(b) for b in qs]


@router.post("/borrowings/{pk}/return", response_model=schemas.BorrowingOut, summary="Кітапты қайтарып алу", responses=ERR)
def return_book(pk: int, user: User = Depends(librarian)):
    return borrowing_out(_run(services.return_book, user, pk))


admin_router = APIRouter(prefix="/admin", tags=["Әкімші"])


@admin_router.get("/stats", response_model=schemas.StatsOut, summary="Кітапхана статистикасы")
def stats(_: User = Depends(require_roles(Role.ADMIN))):
    """Веб-интерфейстегі «Статистика» бетінің көрсеткіштері (library/views.py → stats)."""
    today = timezone.localdate()
    by_status = dict(Reservation.objects.values_list("status").annotate(n=Count("id")))
    issued = by_status.get(Reservation.ISSUED, 0)
    decided = sum(by_status.get(s, 0) for s in (Reservation.ISSUED, Reservation.EXPIRED, Reservation.CANCELLED,
                                                  Reservation.REJECTED))
    copies_total = BookCopy.objects.exclude(status=BookCopy.LOST).count()
    in_use = BookCopy.objects.filter(status__in=[BookCopy.RESERVED, BookCopy.BORROWED]).count()
    top = Book.objects.annotate(n=Count("reservations")).filter(n__gt=0).order_by("-n", "title")[:5]
    return schemas.StatsOut(
        reservations=sum(by_status.values()),
        active=by_status.get(Reservation.PENDING, 0) + by_status.get(Reservation.CONFIRMED, 0),
        conversion=round(100 * issued / decided, 1) if decided else 0,
        utilization=round(100 * in_use / copies_total, 1) if copies_total else 0,
        overdue=Borrowing.objects.filter(returned_at__isnull=True, due_date__lt=today).count(),
        users=User.objects.filter(is_active=True).count(),
        by_status={s: by_status.get(s, 0) for s, _ in Reservation.STATUSES},
        top_books=[{"id": b.pk, "title": b.title, "reservations": b.n} for b in top])

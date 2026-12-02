"""Брондау және кітап айналымының бизнес-логикасы.

Барлық өзгертетін операциялар transaction.atomic ішінде орындалады. Кітап
данасын таңдау SELECT ... FOR UPDATE SKIP LOCKED сұранысымен жасалады: бір
дананы бір мезетте тек бір транзакция ғана «ұстай» алады, ал қалғандары
құлыпталған жолды өткізіп жіберіп, келесі бос дананы іздейді.
"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Book, BookCopy, Borrowing, Notification, Reservation

POLICY = settings.LIBRARY_POLICY


class ReservationError(Exception):
    """Бизнес-ереже бұзылғанда көтерілетін қате (хабарламасы пайдаланушыға көрсетіледі)."""


def notify(user, kind, message, reservation=None, borrowing=None):
    return Notification.objects.create(user=user, kind=kind, message=message,
                                       reservation=reservation, borrowing=borrowing)


def validate_pickup_date(pickup_date):
    today = timezone.localdate()
    last = today + timedelta(days=POLICY["PICKUP_WINDOW_DAYS"])
    if pickup_date < today:
        raise ReservationError("Алу күні өткен уақытта болмауы тиіс.")
    if pickup_date > last:
        raise ReservationError(f"Алу күнін ең көбі {POLICY['PICKUP_WINDOW_DAYS']} күн алдын таңдауға болады "
                               f"({last:%d.%m.%Y} дейін).")


def create_reservation(user, book: Book, pickup_date) -> Reservation:
    """Студенттің брондау сұранысы: бос дананы құлыптап, брондауды тіркейді."""
    validate_pickup_date(pickup_date)
    with transaction.atomic():
        # Пайдаланушы жолын құлыптау: бір студенттің қатар жіберген сұраныстары
        # кезекпен өңделеді, сондықтан брондау лимитін «айналып өту» мүмкін емес.
        get_user_model().objects.select_for_update().only("id").get(pk=user.pk)
        active = Reservation.objects.filter(user=user, status__in=Reservation.ACTIVE)
        if active.filter(book=book).exists():
            raise ReservationError("Бұл кітапқа сізде белсенді брондау бар.")
        if active.count() >= POLICY["MAX_ACTIVE_RESERVATIONS"]:
            raise ReservationError(f"Бір мезгілде {POLICY['MAX_ACTIVE_RESERVATIONS']} брондаудан артық болмайды.")
        if Borrowing.objects.filter(user=user, copy__book=book, returned_at__isnull=True).exists():
            raise ReservationError("Бұл кітаптың данасы қазір сізде тұр.")

        copy = (BookCopy.objects.select_for_update(skip_locked=True)
                .filter(book=book, status=BookCopy.AVAILABLE).order_by("id").first())
        if copy is None:
            raise ReservationError("Қазір бұл кітаптың бос данасы жоқ.")

        copy.status = BookCopy.RESERVED
        copy.save(update_fields=["status"])
        try:
            with transaction.atomic():
                reservation = Reservation.objects.create(user=user, book=book, copy=copy, pickup_date=pickup_date)
        except IntegrityError:
            # Екінші қорғаныс деңгейі: active_copy_lock UNIQUE индексі
            raise ReservationError("Дана басқа оқырманға брондалып үлгерді, қайта көріңіз.")
        notify(user, "reservation_created",
               f"«{book.title}» кітабына брондау жасалды (дана {copy.inventory_number}). "
               f"Кітапханашының растауын күтіңіз.", reservation=reservation)
    return reservation


def _lock_reservation(pk) -> Reservation:
    return Reservation.objects.select_for_update().select_related("copy", "book", "user").get(pk=pk)


def _release_copy(copy: BookCopy):
    copy.status = BookCopy.AVAILABLE
    copy.save(update_fields=["status"])


def cancel_reservation(user, pk) -> Reservation:
    with transaction.atomic():
        r = _lock_reservation(pk)
        if r.user_id != user.id:
            raise ReservationError("Брондау табылмады.")
        if not r.is_active:
            raise ReservationError("Тек белсенді брондаудан бас тартуға болады.")
        r.status = Reservation.CANCELLED
        r.processed_at = timezone.now()
        r.save()
        _release_copy(r.copy)
        notify(r.user, "reservation_cancelled", f"«{r.book.title}» брондауынан бас тарттыңыз.", reservation=r)
    return r


def confirm_reservation(librarian, pk) -> Reservation:
    with transaction.atomic():
        r = _lock_reservation(pk)
        if r.status != Reservation.PENDING:
            raise ReservationError("Тек қарауда тұрған брондауды растауға болады.")
        r.status = Reservation.CONFIRMED
        r.processed_by, r.processed_at = librarian, timezone.now()
        r.save()
        notify(r.user, "reservation_confirmed",
               f"«{r.book.title}» брондауы расталды. Кітапты {r.pickup_date:%d.%m.%Y} күні "
               f"абонементтен алыңыз (дана {r.copy.inventory_number}, сөре {r.copy.shelf}).", reservation=r)
    return r


def reject_reservation(librarian, pk, reason) -> Reservation:
    if not reason or len(reason.strip()) < 5:
        raise ReservationError("Бас тарту себебін көрсетіңіз (кемінде 5 таңба).")
    with transaction.atomic():
        r = _lock_reservation(pk)
        if r.status != Reservation.PENDING:
            raise ReservationError("Тек қарауда тұрған брондауды қабылдамауға болады.")
        r.status = Reservation.REJECTED
        r.reject_reason = reason.strip()
        r.processed_by, r.processed_at = librarian, timezone.now()
        r.save()
        _release_copy(r.copy)
        notify(r.user, "reservation_rejected", f"«{r.book.title}» брондауы қабылданбады: {r.reject_reason}",
               reservation=r)
    return r


def issue_book(librarian, pk) -> Borrowing:
    """Расталған брондау бойынша кітапты оқырманға беру."""
    with transaction.atomic():
        r = _lock_reservation(pk)
        if r.status != Reservation.CONFIRMED:
            raise ReservationError("Кітапты тек расталған брондау бойынша беруге болады.")
        copy = BookCopy.objects.select_for_update().get(pk=r.copy_id)
        r.status = Reservation.ISSUED
        r.processed_by, r.processed_at = librarian, timezone.now()
        r.save()
        copy.status = BookCopy.BORROWED
        copy.save(update_fields=["status"])
        b = Borrowing.objects.create(reservation=r, copy=copy, user=r.user, issued_by=librarian,
                                     due_date=timezone.localdate() + timedelta(days=POLICY["LOAN_DAYS"]))
        notify(r.user, "book_issued", f"«{r.book.title}» берілді. Қайтару мерзімі: {b.due_date:%d.%m.%Y}.",
               borrowing=b)
    return b


def return_book(librarian, pk) -> Borrowing:
    with transaction.atomic():
        b = Borrowing.objects.select_for_update().select_related("copy__book", "user").get(pk=pk)
        if b.returned_at:
            raise ReservationError("Бұл кітап бұрын қайтарылған.")
        b.returned_at, b.received_by = timezone.now(), librarian
        b.save()
        _release_copy(b.copy)
        notify(b.user, "book_returned", f"«{b.copy.book.title}» қайтарылды. Рақмет!", borrowing=b)
    return b


def expire_reservations(today=None) -> int:
    """Алу күні өтіп кеткен белсенді брондауларды жабады, даналарды босатады."""
    today = today or timezone.localdate()
    count = 0
    for pk in Reservation.objects.filter(status__in=Reservation.ACTIVE, pickup_date__lt=today).values_list("pk", flat=True):
        with transaction.atomic():
            r = _lock_reservation(pk)
            if not r.is_active:
                continue
            r.status = Reservation.EXPIRED
            r.processed_at = timezone.now()
            r.save()
            _release_copy(r.copy)
            notify(r.user, "reservation_expired",
                   f"«{r.book.title}» брондауының мерзімі өтті: кітап {r.pickup_date:%d.%m.%Y} күні алынбады.",
                   reservation=r)
            count += 1
    return count


def send_reminders(today=None) -> int:
    """Алу немесе қайтару мерзімі ертең аяқталатын оқырмандарға ескерту жасайды.

    Бір оқиғаға бір ескерту ғана жіберіледі (қайталанбау тексерісі).
    """
    today = today or timezone.localdate()
    target = today + timedelta(days=POLICY["REMIND_BEFORE_DAYS"])
    sent = 0
    for r in Reservation.objects.filter(status=Reservation.CONFIRMED, pickup_date=target).select_related("book", "user"):
        if not Notification.objects.filter(kind="pickup_reminder", reservation=r).exists():
            notify(r.user, "pickup_reminder",
                   f"Ескерту: «{r.book.title}» кітабын ертең ({r.pickup_date:%d.%m.%Y}) алу қажет, "
                   f"әйтпесе брондау жойылады.", reservation=r)
            sent += 1
    for b in Borrowing.objects.filter(returned_at__isnull=True, due_date=target).select_related("copy__book", "user"):
        if not Notification.objects.filter(kind="due_reminder", borrowing=b).exists():
            notify(b.user, "due_reminder",
                   f"Ескерту: «{b.copy.book.title}» кітабын ертең ({b.due_date:%d.%m.%Y}) қайтару қажет.",
                   borrowing=b)
            sent += 1
    return sent

"""Django модельдерін API схемаларына түрлендіру."""
from library.models import Book, BookCopy, Borrowing, Reservation
from . import schemas


def user_out(u) -> schemas.UserOut:
    return schemas.UserOut(id=u.pk, email=u.email, first_name=u.first_name, last_name=u.last_name,
                           role=u.role_code, group_name=u.group_name or "", student_id=u.student_id)


def book_out(b: Book) -> schemas.BookOut:
    return schemas.BookOut(id=b.pk, title=b.title, authors=b.authors_line, isbn=b.isbn, publisher=b.publisher,
                           year=b.year, pages=b.pages, language=b.language, category=b.category.name,
                           category_id=b.category_id, available=b.available, total=b.total)


def copy_out(c: BookCopy) -> schemas.CopyOut:
    return schemas.CopyOut(id=c.pk, inventory_number=c.inventory_number, status=c.status,
                           status_label=c.get_status_display(), shelf=c.shelf)


def reservation_out(r: Reservation) -> schemas.ReservationOut:
    return schemas.ReservationOut(
        id=r.pk, book_id=r.book_id, book_title=r.book.title, reader=r.user.get_full_name(), reader_email=r.user.email,
        inventory_number=r.copy.inventory_number, shelf=r.copy.shelf, status=r.status,
        status_label=r.get_status_display(), pickup_date=r.pickup_date, created_at=r.created_at,
        reject_reason=r.reject_reason)


def borrowing_out(b: Borrowing) -> schemas.BorrowingOut:
    return schemas.BorrowingOut(id=b.pk, book_title=b.copy.book.title, reader=b.user.get_full_name(),
                                inventory_number=b.copy.inventory_number, issued_at=b.issued_at,
                                due_date=b.due_date, returned_at=b.returned_at, is_overdue=b.is_overdue)

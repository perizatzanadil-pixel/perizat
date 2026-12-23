"""Студенттің брондаулары мен хабарламалары."""
from fastapi import APIRouter, Depends, HTTPException

from accounts.models import Role, User
from library import services
from library.models import Book, Notification, Reservation

from .. import schemas
from ..deps import require_roles, get_current_user
from ..serializers import reservation_out

router = APIRouter(tags=["Брондау"])
notifications_router = APIRouter(tags=["Хабарламалар"])
student = require_roles(Role.STUDENT)


@router.post("/reservations", response_model=schemas.ReservationOut, status_code=201,
             summary="Кітапты брондау", responses={400: {"model": schemas.Message}, 404: {"model": schemas.Message}})
def create(data: schemas.ReservationIn, user: User = Depends(student)):
    """services.create_reservation шақырылады: бос дана SELECT … FOR UPDATE SKIP LOCKED
    арқылы құлыпталады, 3 белсенді брондау шегі және 7 күндік алу терезесі тексеріледі."""
    try:
        book = Book.objects.get(pk=data.book_id)
    except Book.DoesNotExist:
        raise HTTPException(404, "Кітап табылмады.")
    try:
        r = services.create_reservation(user, book, data.pickup_date)
    except services.ReservationError as e:
        raise HTTPException(400, str(e))
    return reservation_out(Reservation.objects.select_related("book", "copy", "user").get(pk=r.pk))


@router.get("/reservations/my", response_model=list[schemas.ReservationOut], summary="Менің брондауларым")
def my(user: User = Depends(get_current_user)):
    qs = Reservation.objects.filter(user=user).select_related("book", "copy", "user")
    return [reservation_out(r) for r in qs]


@router.post("/reservations/{pk}/cancel", response_model=schemas.ReservationOut, summary="Брондаудан бас тарту",
             responses={400: {"model": schemas.Message}})
def cancel(pk: int, user: User = Depends(get_current_user)):
    try:
        r = services.cancel_reservation(user, pk)
    except (services.ReservationError, Reservation.DoesNotExist) as e:
        raise HTTPException(400, str(e) if isinstance(e, services.ReservationError) else "Брондау табылмады.")
    return reservation_out(r)


@notifications_router.get("/notifications", response_model=list[schemas.NotificationOut], summary="Хабарламалар")
def notifications(unread: bool = False, user: User = Depends(get_current_user)):
    qs = Notification.objects.filter(user=user)
    if unread:
        qs = qs.filter(is_read=False)
    return [schemas.NotificationOut(id=n.pk, kind=n.kind, message=n.message, is_read=n.is_read,
                                    created_at=n.created_at) for n in qs[:100]]


@notifications_router.post("/notifications/read-all", response_model=schemas.Message,
                          summary="Барлығын оқылды деп белгілеу")
def read_all(user: User = Depends(get_current_user)):
    n = Notification.objects.filter(user=user, is_read=False).update(is_read=True)
    return schemas.Message(detail=f"{n} хабарлама оқылды деп белгіленді.")

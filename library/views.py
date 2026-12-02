import csv
import json
from datetime import datetime, time, timedelta
from xml.sax.saxutils import escape

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.forms import RoleForm
from accounts.models import Role, User

from . import services
from .forms import AddCopiesForm, BookForm, CopyStatusForm, ReportForm, ReserveForm
from .models import Book, BookCopy, Borrowing, Category, Notification, Reservation
from .permissions import role_required

AVAILABLE = Count("copies", filter=Q(copies__status=BookCopy.AVAILABLE), distinct=True)
TOTAL = Count("copies", distinct=True)


def books_qs():
    return (Book.objects.select_related("category")
            .prefetch_related("bookauthor_set__author")
            .annotate(available=AVAILABLE, total=TOTAL))


# ------------------------------------------------------------------ студент беттері
def home(request):
    stats = {
        "books": Book.objects.count(),
        "copies": BookCopy.objects.exclude(status=BookCopy.LOST).count(),
        "available": BookCopy.objects.filter(status=BookCopy.AVAILABLE).count(),
        "readers": User.objects.filter(role__code=Role.STUDENT).count(),
    }
    newest = books_qs().order_by("-created_at", "-id")[:4]
    categories = Category.objects.annotate(n=Count("books")).order_by("-n", "name")[:6]
    return render(request, "library/home.html", {"stats": stats, "newest": newest, "categories": categories})


def catalog(request):
    qs = books_qs()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(authors__full_name__icontains=q) | Q(isbn=q)).distinct()
    cat = request.GET.get("category")
    if cat and cat.isdigit():
        qs = qs.filter(category_id=int(cat))
    lang = request.GET.get("language")
    if lang in dict(Book.LANGUAGES):
        qs = qs.filter(language=lang)
    if request.GET.get("available") == "1":
        qs = qs.filter(available__gt=0)
    sort = request.GET.get("sort", "title")
    qs = qs.order_by({"title": "title", "new": "-year", "popular": "-total"}.get(sort, "title"), "id")
    page = Paginator(qs, 8).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "library/catalog.html", {
        "page": page, "q": q, "categories": Category.objects.all(), "languages": Book.LANGUAGES,
        "params": params.urlencode(), "selected": request.GET})


def book_detail(request, pk):
    book = get_object_or_404(books_qs(), pk=pk)
    copies = book.copies.all()
    active = None
    if request.user.is_authenticated:
        active = Reservation.objects.filter(user=request.user, book=book, status__in=Reservation.ACTIVE).first()
    return render(request, "library/book_detail.html", {
        "book": book, "copies": copies, "form": ReserveForm(), "active": active,
        "open_modal": request.GET.get("reserve") == "1"})


@login_required
@require_POST
def reserve(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.user.role_code != Role.STUDENT:
        messages.error(request, "Кітапты тек студент рөліндегі пайдаланушы брондай алады.")
        return redirect("library:book", pk=pk)
    form = ReserveForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Алу күнін дұрыс таңдаңыз.")
        return redirect("library:book", pk=pk)
    try:
        r = services.create_reservation(request.user, book, form.cleaned_data["pickup_date"])
    except services.ReservationError as e:
        messages.error(request, str(e))
        return redirect("library:book", pk=pk)
    messages.success(request, f"Брондау №{r.pk} жасалды. Кітапханашы растағанда хабарлама келеді.")
    return redirect("library:my_reservations")


@login_required
def profile(request):
    u = request.user
    notes = u.notifications.select_related(None)[:15]
    ctx = {
        "notes": notes,
        "active_count": u.reservations.filter(status__in=Reservation.ACTIVE).count(),
        "borrowed_count": u.borrowings.filter(returned_at__isnull=True).count(),
        "total_count": u.reservations.count(),
    }
    return render(request, "library/profile.html", ctx)


@login_required
@require_POST
def mark_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect("library:profile")


@login_required
def my_reservations(request):
    u = request.user
    res = u.reservations.select_related("book", "copy")
    return render(request, "library/my_reservations.html", {
        "active": res.filter(status__in=Reservation.ACTIVE),
        "history": res.exclude(status__in=Reservation.ACTIVE)[:30],
        "borrowings": u.borrowings.select_related("copy__book").filter(returned_at__isnull=True),
        "today": timezone.localdate()})


@login_required
@require_POST
def cancel(request, pk):
    try:
        services.cancel_reservation(request.user, pk)
        messages.success(request, "Брондаудан бас тарттыңыз, дана басқа оқырмандарға қолжетімді.")
    except (services.ReservationError, Reservation.DoesNotExist) as e:
        messages.error(request, str(e) or "Брондау табылмады.")
    return redirect("library:my_reservations")


def cover(request, pk):
    """Кітап мұқабасын SVG түрінде жасайды (авторлық құқық объектісі болып табылатын
    нақты мұқабалардың орнына — атауы мен авторы бар бірегей «типографиялық» мұқаба)."""
    book = get_object_or_404(Book, pk=pk)
    palette = ["#0f2a4a", "#1d3f6e", "#26415a", "#3b2f4a", "#1f4d4a", "#4a2f2f", "#2f3e4a"]
    color = palette[book.category_id % len(palette)]
    words, lines, cur = book.title.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 16 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    lines = lines[:5]
    tspans = "".join(f'<tspan x="20" dy="{0 if i == 0 else 26}">{escape(t)}</tspan>' for i, t in enumerate(lines))
    author = escape((book.authors_line or "")[:28])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300">
<rect width="200" height="300" fill="{color}"/><rect x="10" y="10" width="180" height="280" fill="none" stroke="#c9a227" stroke-width="1.5"/>
<rect x="20" y="40" width="40" height="3" fill="#c9a227"/>
<text x="20" y="80" font-family="Georgia, serif" font-size="20" fill="#ffffff" font-weight="bold">{tspans}</text>
<text x="20" y="250" font-family="Arial, sans-serif" font-size="11" fill="#e8dcae">{author}</text>
<text x="20" y="270" font-family="Arial, sans-serif" font-size="10" fill="#9fb3c8">{book.year} · {escape(book.category.name[:20])}</text></svg>"""
    resp = HttpResponse(svg, content_type="image/svg+xml")
    resp["Cache-Control"] = "max-age=3600"
    return resp


# ------------------------------------------------------------------ кітапханашы
@role_required("librarian")
def librarian_panel(request):
    today = timezone.localdate()
    base = Reservation.objects.select_related("user", "book", "copy")
    return render(request, "library/librarian.html", {
        "pending": base.filter(status=Reservation.PENDING).order_by("pickup_date", "created_at"),
        "confirmed": base.filter(status=Reservation.CONFIRMED).order_by("pickup_date"),
        "borrowings": Borrowing.objects.filter(returned_at__isnull=True).select_related("user", "copy__book").order_by("due_date"),
        "today": today})


@role_required("librarian")
@require_POST
def reservation_action(request, pk, action):
    try:
        if action == "confirm":
            services.confirm_reservation(request.user, pk)
            messages.success(request, f"Брондау №{pk} расталды.")
        elif action == "reject":
            services.reject_reservation(request.user, pk, request.POST.get("reason", ""))
            messages.success(request, f"Брондау №{pk} қабылданбады.")
        elif action == "issue":
            b = services.issue_book(request.user, pk)
            messages.success(request, f"Кітап берілді, қайтару мерзімі {b.due_date:%d.%m.%Y}.")
    except services.ReservationError as e:
        messages.error(request, str(e))
    return redirect("library:librarian")


@role_required("librarian")
@require_POST
def return_book(request, pk):
    try:
        services.return_book(request.user, pk)
        messages.success(request, "Кітап қайтарылды, дана сөреге оралды.")
    except services.ReservationError as e:
        messages.error(request, str(e))
    return redirect("library:librarian")


@role_required("librarian")
def manage_books(request):
    qs = books_qs()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(authors__full_name__icontains=q)).distinct()
    page = Paginator(qs.order_by("title"), 15).get_page(request.GET.get("page"))
    condition = BookCopy.objects.values("status").annotate(n=Count("id"))
    return render(request, "library/manage_books.html", {
        "page": page, "q": q, "condition": {c["status"]: c["n"] for c in condition}})


@role_required("librarian")
def book_edit(request, pk=None):
    book = get_object_or_404(Book, pk=pk) if pk else None
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, f"«{book.title}» сақталды.")
        return redirect("library:copies", pk=book.pk)
    return render(request, "library/book_form.html", {"form": form, "book": book})


@role_required("librarian")
@require_POST
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.reservations.exists() or Borrowing.objects.filter(copy__book=book).exists():
        messages.error(request, "Брондау немесе беру тарихы бар кітапты жоюға болмайды — даналарын «жоғалған» "
                                "немесе «жөндеуде» күйіне ауыстырыңыз.")
    else:
        title = book.title
        book.delete()
        messages.success(request, f"«{title}» каталогтан жойылды.")
    return redirect("library:manage_books")


@role_required("librarian")
def copies(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = AddCopiesForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        prefix = f"INV-{book.pk:04d}-"
        last = book.copies.filter(inventory_number__startswith=prefix).count()
        for i in range(form.cleaned_data["count"]):
            BookCopy.objects.create(book=book, inventory_number=f"{prefix}{last + i + 1:03d}",
                                    shelf=form.cleaned_data["shelf"])
        messages.success(request, f"{form.cleaned_data['count']} дана қосылды.")
        return redirect("library:copies", pk=pk)
    return render(request, "library/copies.html", {
        "book": book, "copies": book.copies.all(), "form": form, "status_form": CopyStatusForm()})


@role_required("librarian")
@require_POST
def copy_status(request, pk):
    copy = get_object_or_404(BookCopy, pk=pk)
    form = CopyStatusForm(request.POST)
    if copy.status in (BookCopy.RESERVED, BookCopy.BORROWED):
        messages.error(request, "Брондалған немесе оқырмандағы дананың күйін қолмен өзгертуге болмайды.")
    elif form.is_valid():
        copy.status = form.cleaned_data["status"]
        copy.save(update_fields=["status"])
        messages.success(request, f"{copy.inventory_number}: күйі «{copy.get_status_display()}».")
    return redirect("library:copies", pk=copy.book_id)


# ------------------------------------------------------------------ әкімші
@role_required("admin")
def admin_users(request):
    qs = User.objects.select_related("role").order_by("-role__id", "last_name")
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(last_name__icontains=q) | Q(first_name__icontains=q) | Q(email__icontains=q) |
                       Q(student_id=q))
    role = request.GET.get("role")
    if role:
        qs = qs.filter(role__code=role)
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "library/admin_users.html", {
        "page": page, "q": q, "roles": Role.objects.all(), "role": role,
        "forms": {u.pk: RoleForm(instance=u, prefix=f"u{u.pk}") for u in page}})


@role_required("admin")
@require_POST
def admin_user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = RoleForm(request.POST, instance=user, prefix=f"u{pk}")
    if user == request.user:
        messages.error(request, "Өз рөліңізді немесе белсенділігіңізді өзгертуге болмайды.")
    elif form.is_valid():
        form.save()
        messages.success(request, f"{user}: рөлі «{user.role}», {'белсенді' if user.is_active else 'бұғатталған'}.")
    return redirect(request.META.get("HTTP_REFERER") or "library:admin_users")


@role_required("admin")
def stats(request):
    today = timezone.localdate()
    by_status = dict(Reservation.objects.values_list("status").annotate(n=Count("id")))
    labels = dict(Reservation.STATUSES)
    status_rows = [(labels[s], by_status.get(s, 0)) for s, _ in Reservation.STATUSES]
    total_res = sum(by_status.values())
    since = (today.replace(day=1) - timedelta(days=150)).replace(day=1)
    monthly = (Reservation.objects.filter(created_at__date__gte=since)
               .annotate(m=TruncMonth("created_at")).values("m").annotate(n=Count("id")).order_by("m"))
    top_books = (Book.objects.annotate(n=Count("reservations")).filter(n__gt=0).order_by("-n", "title")[:5])
    by_category = Category.objects.annotate(n=Count("books__reservations")).order_by("-n")
    issued = by_status.get(Reservation.ISSUED, 0)
    decided = sum(by_status.get(s, 0) for s in (Reservation.ISSUED, Reservation.EXPIRED, Reservation.CANCELLED,
                                                  Reservation.REJECTED))
    copies_total = BookCopy.objects.exclude(status=BookCopy.LOST).count()
    in_use = BookCopy.objects.filter(status__in=[BookCopy.RESERVED, BookCopy.BORROWED]).count()
    kpi = {
        "reservations": total_res,
        "active": by_status.get(Reservation.PENDING, 0) + by_status.get(Reservation.CONFIRMED, 0),
        "conversion": round(100 * issued / decided, 1) if decided else 0,
        "utilization": round(100 * in_use / copies_total, 1) if copies_total else 0,
        "overdue": Borrowing.objects.filter(returned_at__isnull=True, due_date__lt=today).count(),
        "users": User.objects.filter(is_active=True).count(),
    }
    form = ReportForm(initial={"date_from": today.replace(day=1), "date_to": today})
    chart = {
        "months": [f"{row['m']:%m.%Y}" for row in monthly], "monthly": [row["n"] for row in monthly],
        "status_labels": [s for s, _ in status_rows], "status_values": [n for _, n in status_rows],
        "cat_labels": [c.name for c in by_category], "cat_values": [c.n for c in by_category],
    }
    return render(request, "library/stats.html", {
        "kpi": kpi, "status_rows": status_rows, "top_books": top_books, "form": form,
        "chart_json": json.dumps(chart, ensure_ascii=False)})


@role_required("admin")
def report_csv(request):
    form = ReportForm(request.GET)
    if not form.is_valid():
        messages.error(request, "Есеп кезеңін дұрыс көрсетіңіз.")
        return redirect("library:stats")
    d1, d2 = form.cleaned_data["date_from"], form.cleaned_data["date_to"]
    # __date іздеуі MySQL-де CONVERT_TZ функциясына сүйенеді; оның орнына жергілікті
    # уақыт белдеуіндегі тәулік шекараларымен нақты datetime аралығы беріледі.
    tz = timezone.get_current_timezone()
    start = datetime.combine(d1, time.min, tzinfo=tz)
    end = datetime.combine(d2 + timedelta(days=1), time.min, tzinfo=tz)
    rows = (Reservation.objects.filter(created_at__gte=start, created_at__lt=end)
            .select_related("user", "book", "copy", "processed_by").order_by("created_at"))
    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="reservations_{d1}_{d2}.csv"'
    resp.write("﻿")  # Excel кириллицаны дұрыс ашуы үшін BOM
    w = csv.writer(resp, delimiter=";")
    w.writerow(["№", "Құрылған", "Оқырман", "Тобы", "Кітап", "Дана", "Алу күні", "Мәртебе", "Өңдеген"])
    for r in rows:
        w.writerow([r.pk, timezone.localtime(r.created_at).strftime("%d.%m.%Y %H:%M"), r.user.get_full_name(),
                    r.user.group_name, r.book.title, r.copy.inventory_number, r.pickup_date.strftime("%d.%m.%Y"),
                    r.get_status_display(), r.processed_by or ""])
    return resp

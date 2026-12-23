from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class Category(models.Model):
    name = models.CharField("атауы", max_length=100, unique=True)
    description = models.CharField("сипаттамасы", max_length=255, blank=True)

    class Meta:
        db_table = "categories"
        ordering = ["name"]
        verbose_name_plural = "санаттар"

    def __str__(self):
        return self.name


class Author(models.Model):
    full_name = models.CharField("аты-жөні", max_length=150, db_index=True)
    country = models.CharField("елі", max_length=60, blank=True)

    class Meta:
        db_table = "authors"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Book(models.Model):
    """Библиографиялық жазба (басылым). Физикалық даналары — BookCopy."""
    LANGUAGES = [("kk", "қазақша"), ("ru", "орысша"), ("en", "ағылшынша")]

    title = models.CharField("атауы", max_length=255, db_index=True)
    isbn = models.CharField("ISBN", max_length=13, unique=True, null=True, blank=True,
                            validators=[RegexValidator(r"^(\d{9}[\dX]|\d{13})$", "ISBN 10 немесе 13 таңба")])
    publisher = models.CharField("баспа", max_length=120, blank=True)
    year = models.PositiveSmallIntegerField("жылы", validators=[MinValueValidator(1900), MaxValueValidator(2100)])
    pages = models.PositiveSmallIntegerField("беттер саны", null=True, blank=True)
    language = models.CharField("тілі", max_length=2, choices=LANGUAGES, default="kk")
    description = models.TextField("аннотация", blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="books", verbose_name="санаты")
    authors = models.ManyToManyField(Author, through="BookAuthor", related_name="books", verbose_name="авторлары")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "books"
        ordering = ["title"]

    def __str__(self):
        return self.title

    @property
    def authors_line(self):
        # .all() алдын ала жүктелген (prefetch_related) деректерді қолданады, ал сұрыптау
        # Python-да жасалады: order_by() қосылса, әр кітапқа жеке SQL сұраныс кетер еді (N+1).
        links = sorted(self.bookauthor_set.all(), key=lambda ba: ba.position)
        return ", ".join(ba.author.full_name for ba in links)


class BookAuthor(models.Model):
    """«Көпке-көп» байланысының аралық кестесі: авторлардың реті сақталады."""
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.PROTECT)
    position = models.PositiveSmallIntegerField("реті", default=1)

    class Meta:
        db_table = "book_authors"
        constraints = [models.UniqueConstraint(fields=["book", "author"], name="uq_book_author")]


class BookCopy(models.Model):
    """Кітаптың инвентарлық нөмірі бар нақты данасы."""
    AVAILABLE, RESERVED, BORROWED, REPAIR, LOST = "available", "reserved", "borrowed", "repair", "lost"
    STATUSES = [(AVAILABLE, "сөреде"), (RESERVED, "брондалған"), (BORROWED, "оқырманда"),
                (REPAIR, "жөндеуде"), (LOST, "жоғалған")]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="copies")
    inventory_number = models.CharField("инвентарлық нөмір", max_length=20, unique=True)
    status = models.CharField("күйі", max_length=10, choices=STATUSES, default=AVAILABLE, db_index=True)
    shelf = models.CharField("сөре", max_length=20, blank=True)
    acquired_at = models.DateField("түскен күні", default=timezone.localdate)

    class Meta:
        db_table = "book_copies"
        ordering = ["inventory_number"]
        indexes = [models.Index(fields=["book", "status"], name="ix_copy_book_status")]

    def __str__(self):
        return f"{self.inventory_number} ({self.book.title})"


class Reservation(models.Model):
    PENDING, CONFIRMED, REJECTED, CANCELLED, ISSUED, EXPIRED = (
        "pending", "confirmed", "rejected", "cancelled", "issued", "expired")
    STATUSES = [(PENDING, "қарауда"), (CONFIRMED, "расталды"), (REJECTED, "қабылданбады"),
                (CANCELLED, "бас тартылды"), (ISSUED, "берілді"), (EXPIRED, "мерзімі өтті")]
    ACTIVE = (PENDING, CONFIRMED)

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="reservations")
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="reservations")
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="reservations")
    status = models.CharField("мәртебесі", max_length=10, choices=STATUSES, default=PENDING, db_index=True)
    pickup_date = models.DateField("алу күні")
    created_at = models.DateTimeField(auto_now_add=True)
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name="processed_reservations")
    processed_at = models.DateTimeField(null=True, blank=True)
    reject_reason = models.CharField("себебі", max_length=255, blank=True)
    # Белсенді брондау кезінде = copy_id, әйтпесе NULL. UNIQUE индекс бір данаға
    # екі белсенді брондауды ДҚ деңгейінде болдырмайды (MySQL-де шартты индекс жоқ,
    # ал NULL мәндері UNIQUE индекске кедергі келтірмейді).
    active_copy_lock = models.PositiveBigIntegerField(null=True, blank=True, unique=True, editable=False)

    class Meta:
        db_table = "reservations"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"#{self.pk} {self.book} — {self.get_status_display()}"

    @property
    def is_active(self):
        return self.status in self.ACTIVE

    def save(self, *args, **kwargs):
        self.active_copy_lock = self.copy_id if self.status in self.ACTIVE else None
        super().save(*args, **kwargs)


class Borrowing(models.Model):
    """Кітапты беру және қайтару фактісі."""
    reservation = models.OneToOneField(Reservation, on_delete=models.PROTECT, null=True, blank=True,
                                       related_name="borrowing")
    copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name="borrowings")
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="borrowings")
    issued_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="issued_borrowings")
    issued_at = models.DateTimeField(default=timezone.now)
    due_date = models.DateField("қайтару мерзімі")
    returned_at = models.DateTimeField(null=True, blank=True)
    received_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="received_borrowings")
    # Қайтарылмаған беру кезінде = copy_id: бір дананы екі адамға қатар беруге болмайды
    active_copy_lock = models.PositiveBigIntegerField(null=True, blank=True, unique=True, editable=False)

    class Meta:
        db_table = "borrowings"
        ordering = ["-issued_at"]

    @property
    def is_overdue(self):
        return self.returned_at is None and self.due_date < timezone.localdate()

    def save(self, *args, **kwargs):
        self.active_copy_lock = self.copy_id if self.returned_at is None else None
        super().save(*args, **kwargs)


class Notification(models.Model):
    KINDS = [
        ("reservation_created", "брондау жасалды"), ("reservation_confirmed", "брондау расталды"),
        ("reservation_rejected", "брондау қабылданбады"), ("reservation_cancelled", "брондаудан бас тартылды"),
        ("reservation_expired", "брондау мерзімі өтті"), ("pickup_reminder", "алу мерзімі жақындады"),
        ("book_issued", "кітап берілді"), ("book_returned", "кітап қайтарылды"),
        ("due_reminder", "қайтару мерзімі жақындады"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=30, choices=KINDS)
    message = models.CharField(max_length=500)
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, null=True, blank=True)
    borrowing = models.ForeignKey(Borrowing, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["user", "is_read"], name="ix_notif_user_read")]

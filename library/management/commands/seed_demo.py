"""Демо-деректер: python manage.py seed_demo

Каталог нақты оқулықтар мен көркем шығармалардың атаулары мен авторларынан
тұрады (ISBN мен бет саны әдейі толтырылмаған). Пайдаланушылар мен брондау
тарихы — ойдан құрастырылған демонстрациялық деректер.
"""
import random
from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import Role, User
from library import services
from library.models import (Author, Book, BookAuthor, BookCopy, Borrowing, Category, Notification,
                            Reservation)

CATEGORIES = {
    "Бағдарламалау": "Бағдарламалау тілдері және код сапасы",
    "Деректер базасы": "Деректер базасын жобалау және басқару жүйелері",
    "Бағдарламалық инженерия": "Талаптар, жобалау, UML, үлгілер",
    "Алгоритмдер": "Алгоритмдер мен деректер құрылымдары",
    "Жасанды интеллект": "Машиналық оқыту және ЖИ әдістері",
    "Компьютерлік желілер": "Желілік технологиялар мен хаттамалар",
    "Математика": "Математикалық талдау және сызықтық алгебра",
    "Экономика": "Экономикалық теория негіздері",
    "Көркем әдебиет": "Қазақ және әлем әдебиеті",
}

# title, [authors], publisher, year, language, category, copies, description
BOOKS = [
    ("Python Crash Course", ["Eric Matthes"], "No Starch Press", 2023, "en", "Бағдарламалау", 4,
     "Python тілін практикалық жобалар арқылы үйретуге арналған кіріспе курс."),
    ("Fluent Python", ["Luciano Ramalho"], "O'Reilly Media", 2022, "en", "Бағдарламалау", 2,
     "Python тілінің деректер моделі мен идиомаларын терең түсіндіретін кітап."),
    ("Clean Code", ["Robert C. Martin"], "Prentice Hall", 2008, "en", "Бағдарламалау", 3,
     "Оқылатын және сүйемелдеуге ыңғайлы код жазу қағидаттары."),
    ("Design Patterns", ["Erich Gamma", "Richard Helm", "Ralph Johnson", "John Vlissides"], "Addison-Wesley", 1994,
     "en", "Бағдарламалық инженерия", 2, "Объектіге бағытталған жобалаудың 23 классикалық үлгісі."),
    ("Database System Concepts", ["Abraham Silberschatz", "Henry F. Korth", "S. Sudarshan"], "McGraw-Hill", 2019,
     "en", "Деректер базасы", 4, "Реляциялық модель, SQL, транзакциялар және сақтау құрылымдары."),
    ("Fundamentals of Database Systems", ["Ramez Elmasri", "Shamkant B. Navathe"], "Pearson", 2016, "en",
     "Деректер базасы", 3, "ER-модельдеу, нормализация және ДҚБЖ архитектурасы."),
    ("Software Engineering", ["Ian Sommerville"], "Pearson", 2015, "en", "Бағдарламалық инженерия", 3,
     "Бағдарламалық жасақтаманың өмірлік циклі, талаптар инженериясы және тестілеу."),
    ("UML Distilled", ["Martin Fowler"], "Addison-Wesley", 2003, "en", "Бағдарламалық инженерия", 2,
     "UML диаграммаларын практикада қолданудың қысқаша нұсқаулығы."),
    ("Introduction to Algorithms", ["Thomas H. Cormen", "Charles E. Leiserson", "Ronald L. Rivest",
                                    "Clifford Stein"], "MIT Press", 2022, "en", "Алгоритмдер", 3,
     "Алгоритмдерді талдау мен жобалаудың іргелі оқулығы."),
    ("Artificial Intelligence: A Modern Approach", ["Stuart Russell", "Peter Norvig"], "Pearson", 2020, "en",
     "Жасанды интеллект", 2, "Жасанды интеллекттің негізгі әдістеріне жүйелі шолу."),
    ("Deep Learning", ["Ian Goodfellow", "Yoshua Bengio", "Aaron Courville"], "MIT Press", 2016, "en",
     "Жасанды интеллект", 1, "Терең нейрондық желілердің теориялық негіздері."),
    ("Computer Networks", ["Andrew S. Tanenbaum", "David J. Wetherall"], "Pearson", 2011, "en",
     "Компьютерлік желілер", 2, "Желілік модельдер мен хаттамаларды деңгейлер бойынша қарастырады."),
    ("Calculus", ["James Stewart"], "Cengage Learning", 2015, "en", "Математика", 5,
     "Бір және көп айнымалы функциялардың математикалық талдауы."),
    ("Linear Algebra and Its Applications", ["David C. Lay", "Steven R. Lay", "Judi J. McDonald"], "Pearson",
     2016, "en", "Математика", 3, "Сызықтық алгебра және оның қолданбалары."),
    ("Principles of Economics", ["N. Gregory Mankiw"], "Cengage Learning", 2020, "en", "Экономика", 3,
     "Микро- және макроэкономиканың негізгі қағидаттары."),
    ("Мастер и Маргарита", ["Михаил Булгаков"], "", 1967, "ru", "Көркем әдебиет", 2,
     "Роман. Демо-каталогта жылы ретінде алғашқы басылым жылы көрсетілген."),
    ("Бақытсыз Жамал", ["Міржақып Дулатұлы"], "", 1910, "kk", "Көркем әдебиет", 2,
     "Қазақ әдебиетіндегі алғашқы романдардың бірі. Жылы — алғашқы басылым жылы."),
    ("Менің атым Қожа", ["Бердібек Соқпақбаев"], "", 1957, "kk", "Көркем әдебиет", 3,
     "Мектеп оқушысы туралы повесть. Жылы — алғашқы басылым жылы."),
]

STUDENTS = [
    ("Айгерім", "Сапарова", "ИТ-21"), ("Нұрлан", "Әбілов", "ИТ-21"), ("Дана", "Жұмабаева", "ИТ-22"),
    ("Ерлан", "Тоқтаров", "ИТ-22"), ("Мадина", "Қасымова", "ЭК-21"), ("Арман", "Серіков", "ЭК-21"),
    ("Әсел", "Бекова", "ПМ-23"), ("Нұрсұлтан", "Омаров", "ПМ-23"), ("Жанель", "Ахметова", "ИТ-23"),
    ("Бауыржан", "Мұқанов", "ИТ-23"), ("Томирис", "Әлиева", "ФЛ-22"), ("Санжар", "Иманов", "ФЛ-22"),
]


class Command(BaseCommand):
    help = "Каталогты, пайдаланушыларды және брондау тарихын демо-деректермен толтырады"

    @transaction.atomic
    def handle(self, *args, **options):
        rnd = random.Random(2026)
        for m in (Notification, Borrowing, Reservation, BookCopy, BookAuthor, Book, Author, Category):
            m.objects.all().delete()
        User.objects.all().delete()
        role = {r.code: r for r in Role.objects.all()}

        admin = User.objects.create_superuser("admin@unilib.kz", "Admin2026!", first_name="Ғалым",
                                              last_name="Әкімшіұлы")
        librarians = [User.objects.create_user(e, "Libr2026!", first_name=f, last_name=l, role=role["librarian"])
                      for e, f, l in [("librarian@unilib.kz", "Сәуле", "Нұрғалиева"),
                                      ("librarian2@unilib.kz", "Гүлнар", "Есенова")]]
        students = []
        for i, (f, l, g) in enumerate(STUDENTS, start=1):
            email = "student@unilib.kz" if i == 1 else f"student{i}@unilib.kz"
            students.append(User.objects.create_user(email, "Stud2026!", first_name=f, last_name=l, group_name=g,
                                                     student_id=f"2023{i:04d}", role=role["student"]))

        cats = {n: Category.objects.create(name=n, description=d) for n, d in CATEGORIES.items()}
        books = []
        today = timezone.localdate()
        for title, authors, pub, year, lang, cat, n, desc in BOOKS:
            b = Book.objects.create(title=title, publisher=pub, year=year, language=lang, category=cats[cat],
                                    description=desc)
            for pos, name in enumerate(authors, start=1):
                BookAuthor.objects.create(book=b, author=Author.objects.get_or_create(full_name=name)[0], position=pos)
            for k in range(1, n + 1):
                BookCopy.objects.create(book=b, inventory_number=f"INV-{b.pk:04d}-{k:03d}",
                                        shelf=f"{'АБВГДЕЖЗИ'[list(CATEGORIES).index(cat)]}-{rnd.randint(1, 20)}",
                                        acquired_at=today - timedelta(days=rnd.randint(200, 1500)))
            books.append(b)
        Book.objects.filter(title="Fluent Python").update(created_at=timezone.now() + timedelta(seconds=5))

        # ---- 6 айлық жабық тарих (статистика үшін)
        weights = [5, 3, 3, 2, 6, 4, 3, 2, 4, 3, 1, 2, 4, 2, 2, 2, 1, 2]
        outcomes = ["returned"] * 6 + ["cancelled"] * 2 + ["expired"] * 1 + ["rejected"] * 1
        tz = timezone.get_current_timezone()
        for _ in range(140):
            book = rnd.choices(books, weights=weights)[0]
            copy = rnd.choice(list(book.copies.all()))
            user = rnd.choice(students)
            created = today - timedelta(days=rnd.randint(8, 175))
            created_dt = datetime.combine(created, time(rnd.randint(9, 18), rnd.randint(0, 59)), tzinfo=tz)
            pickup = created + timedelta(days=rnd.randint(0, 3))
            outcome = rnd.choice(outcomes)
            lib = rnd.choice(librarians)
            status = {"returned": Reservation.ISSUED, "cancelled": Reservation.CANCELLED,
                      "expired": Reservation.EXPIRED, "rejected": Reservation.REJECTED}[outcome]
            r = Reservation.objects.create(user=user, book=book, copy=copy, pickup_date=pickup, status=status,
                                           processed_by=None if outcome in ("cancelled", "expired") else lib,
                                           processed_at=created_dt + timedelta(hours=3),
                                           reject_reason="Дана жөндеуге жіберілді" if outcome == "rejected" else "")
            Reservation.objects.filter(pk=r.pk).update(created_at=created_dt)
            if outcome == "returned":
                issued = datetime.combine(pickup, time(11, 0), tzinfo=tz)
                Borrowing.objects.create(reservation=r, copy=copy, user=user, issued_by=lib, issued_at=issued,
                                         due_date=pickup + timedelta(days=14),
                                         returned_at=issued + timedelta(days=rnd.randint(5, 16)), received_by=lib)

        # ---- ағымдағы жағдай: нақты сервистер арқылы
        def reserve(u, title, days):
            return services.create_reservation(u, Book.objects.get(title=title), today + timedelta(days=days))

        s = students
        reserve(s[1], "Clean Code", 1)
        reserve(s[2], "Database System Concepts", 2)
        reserve(s[3], "Deep Learning", 1)                       # жалғыз дана → бос дана қалмайды
        r = reserve(s[4], "Calculus", 1)
        services.confirm_reservation(librarians[0], r.pk)       # ертеңге расталған → ескерту
        r = reserve(s[5], "Software Engineering", 0)
        services.confirm_reservation(librarians[0], r.pk)
        r = reserve(s[0], "Introduction to Algorithms", 0)
        services.confirm_reservation(librarians[0], r.pk)
        services.issue_book(librarians[0], r.pk)
        r = reserve(s[0], "Fundamentals of Database Systems", 3)
        services.confirm_reservation(librarians[1], r.pk)
        for st, title, back in [(s[6], "Principles of Economics", 16), (s[7], "Computer Networks", 13),
                                (s[8], "Python Crash Course", 5)]:
            r = reserve(st, title, 0)
            services.confirm_reservation(librarians[1], r.pk)
            b = services.issue_book(librarians[1], r.pk)
            Borrowing.objects.filter(pk=b.pk).update(issued_at=timezone.now() - timedelta(days=back),
                                                     due_date=today - timedelta(days=back) + timedelta(days=14))
        BookCopy.objects.filter(inventory_number="INV-%04d-002" % Book.objects.get(title="Calculus").pk).update(
            status=BookCopy.REPAIR)
        services.send_reminders()
        self.stdout.write(self.style.SUCCESS(
            f"Дайын: {Book.objects.count()} кітап, {BookCopy.objects.count()} дана, {User.objects.count()} "
            f"пайдаланушы, {Reservation.objects.count()} брондау, {Borrowing.objects.count()} беру"))

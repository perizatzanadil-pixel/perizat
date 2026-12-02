"""UniLib жүйесінің тесттері. Іске қосу: python manage.py test -v 2

Тесттер нақты MySQL 8 серверінде (test_library_db) орындалады.
"""
import threading
from datetime import timedelta

from django.db import IntegrityError, close_old_connections, connection, transaction
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Role, User
from library import services
from library.models import Author, Book, BookAuthor, BookCopy, Borrowing, Category, Notification, Reservation

TODAY = timezone.localdate


def make_book(title="Database System Concepts", copies=1, category="Деректер базасы", author="A. Silberschatz"):
    cat, _ = Category.objects.get_or_create(name=category)
    b = Book.objects.create(title=title, year=2019, language="en", category=cat)
    BookAuthor.objects.create(book=b, author=Author.objects.get_or_create(full_name=author)[0], position=1)
    for i in range(copies):
        BookCopy.objects.create(book=b, inventory_number=f"T-{b.pk}-{i}")
    return b


def make_user(email, role="student", password="Stud2026!"):
    return User.objects.create_user(email, password, first_name="Тест", last_name=email.split("@")[0],
                                    role=Role.objects.get(code=role))


class AuthTests(TestCase):
    def setUp(self):
        make_user("ok@unilib.kz")

    def test_login_success(self):
        r = self.client.post(reverse("accounts:login"), {"username": "ok@unilib.kz", "password": "Stud2026!"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_wrong_password(self):
        r = self.client.post(reverse("accounts:login"), {"username": "ok@unilib.kz", "password": "wrong"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Email немесе құпиясөз қате")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_register_creates_student(self):
        data = {"last_name": "Сәкен", "first_name": "Ұлдана", "email": "New@UniLib.kz", "student_id": "20230099",
                "group_name": "ИТ-23", "phone": "+77011234567", "password1": "Kitap2026!", "password2": "Kitap2026!"}
        r = self.client.post(reverse("accounts:register"), data)
        self.assertEqual(r.status_code, 302)
        u = User.objects.get(email="new@unilib.kz")
        self.assertEqual(u.role.code, Role.STUDENT)
        self.assertTrue(u.password.startswith("pbkdf2_sha256$"))  # құпиясөз хеш түрінде

    def test_register_validation(self):
        data = {"last_name": "А", "first_name": "Б", "email": "ok@unilib.kz", "student_id": "12ab",
                "group_name": "Г", "phone": "8701", "password1": "12345678", "password2": "12345678"}
        r = self.client.post(reverse("accounts:register"), data)
        form = r.context["form"]
        self.assertEqual(set(form.errors), {"email", "student_id", "phone", "password2"})


class CatalogTests(TestCase):
    def setUp(self):
        make_book("Database System Concepts", 2)
        make_book("Clean Code", 0, "Бағдарламалау", "Robert C. Martin")

    def test_search_by_title_and_author(self):
        r = self.client.get(reverse("library:catalog"), {"q": "database"})
        self.assertEqual(r.context["page"].paginator.count, 1)
        r = self.client.get(reverse("library:catalog"), {"q": "martin"})
        self.assertEqual([b.title for b in r.context["page"]], ["Clean Code"])

    def test_available_filter(self):
        r = self.client.get(reverse("library:catalog"), {"available": "1"})
        self.assertEqual([b.title for b in r.context["page"]], ["Database System Concepts"])


class ReservationTests(TestCase):
    def setUp(self):
        self.book = make_book(copies=2)
        self.student = make_user("s@unilib.kz")
        self.librarian = make_user("l@unilib.kz", "librarian")
        self.client.force_login(self.student)

    def reserve_via_http(self, book=None, days=1):
        return self.client.post(reverse("library:reserve", args=[(book or self.book).pk]),
                                {"pickup_date": (TODAY() + timedelta(days=days)).isoformat()}, follow=True)

    def test_reservation_saved_correctly(self):
        self.reserve_via_http()
        r = Reservation.objects.get()
        self.assertEqual((r.user, r.book, r.status), (self.student, self.book, Reservation.PENDING))
        self.assertEqual(r.copy.status, BookCopy.RESERVED)
        self.assertEqual(r.active_copy_lock, r.copy_id)
        self.assertTrue(Notification.objects.filter(user=self.student, kind="reservation_created").exists())

    def test_unavailable_book(self):
        empty = make_book("Deep Learning", copies=0)
        r = self.reserve_via_http(empty)
        self.assertContains(r, "бос данасы жоқ")
        self.assertFalse(Reservation.objects.exists())

    def test_pickup_date_window(self):
        r = self.reserve_via_http(days=10)
        self.assertContains(r, "ең көбі 7 күн")
        self.assertFalse(Reservation.objects.exists())

    def test_limit_and_duplicate(self):
        self.reserve_via_http()
        self.assertContains(self.reserve_via_http(), "белсенді брондау бар")
        for i in range(2):
            self.reserve_via_http(make_book(f"Book {i}", 1))
        self.assertContains(self.reserve_via_http(make_book("Book X", 1)), "3 брондаудан артық")
        self.assertEqual(Reservation.objects.filter(status=Reservation.PENDING).count(), 3)

    def test_cancel_releases_copy(self):
        self.reserve_via_http()
        r = Reservation.objects.get()
        self.client.post(reverse("library:cancel", args=[r.pk]))
        r.refresh_from_db()
        self.assertEqual(r.status, Reservation.CANCELLED)
        self.assertIsNone(r.active_copy_lock)
        self.assertEqual(r.copy.status, BookCopy.AVAILABLE)

    def test_full_cycle_confirm_issue_return(self):
        r = services.create_reservation(self.student, self.book, TODAY())
        services.confirm_reservation(self.librarian, r.pk)
        b = services.issue_book(self.librarian, r.pk)
        self.assertEqual(b.due_date, TODAY() + timedelta(days=14))
        self.assertEqual(BookCopy.objects.get(pk=r.copy_id).status, BookCopy.BORROWED)
        services.return_book(self.librarian, b.pk)
        self.assertEqual(BookCopy.objects.get(pk=r.copy_id).status, BookCopy.AVAILABLE)
        kinds = list(Notification.objects.filter(user=self.student).values_list("kind", flat=True))
        self.assertEqual(sorted(kinds), sorted(["reservation_created", "reservation_confirmed", "book_issued",
                                                "book_returned"]))

    def test_reject_requires_reason(self):
        r = services.create_reservation(self.student, self.book, TODAY())
        with self.assertRaises(services.ReservationError):
            services.reject_reservation(self.librarian, r.pk, "")
        services.reject_reservation(self.librarian, r.pk, "Дана жөндеуде")
        self.assertEqual(BookCopy.objects.get(pk=r.copy_id).status, BookCopy.AVAILABLE)

    def test_expire_and_reminders(self):
        r1 = services.create_reservation(self.student, self.book, TODAY())
        services.confirm_reservation(self.librarian, r1.pk)
        self.assertEqual(services.send_reminders(today=TODAY() - timedelta(days=1)), 1)
        self.assertEqual(services.send_reminders(today=TODAY() - timedelta(days=1)), 0)  # қайталанбайды
        self.assertEqual(services.expire_reservations(today=TODAY() + timedelta(days=1)), 1)
        r1.refresh_from_db()
        self.assertEqual(r1.status, Reservation.EXPIRED)
        self.assertEqual(r1.copy.status, BookCopy.AVAILABLE)

    def test_db_unique_lock_blocks_second_active_reservation(self):
        r = services.create_reservation(self.student, self.book, TODAY())
        other = make_user("o@unilib.kz")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Reservation.objects.create(user=other, book=self.book, copy=r.copy, pickup_date=TODAY())


class PermissionTests(TestCase):
    def setUp(self):
        self.student = make_user("s@unilib.kz")
        self.librarian = make_user("l@unilib.kz", "librarian")
        self.admin = make_user("a@unilib.kz", "admin")

    def status(self, user, name):
        self.client.force_login(user)
        return self.client.get(reverse(name)).status_code

    def test_access_matrix(self):
        self.assertEqual(self.status(self.student, "library:librarian"), 403)
        self.assertEqual(self.status(self.student, "library:admin_users"), 403)
        self.assertEqual(self.status(self.librarian, "library:librarian"), 200)
        self.assertEqual(self.status(self.librarian, "library:stats"), 403)
        self.assertEqual(self.status(self.admin, "library:librarian"), 200)
        self.assertEqual(self.status(self.admin, "library:stats"), 200)

    def test_anonymous_redirected_to_login(self):
        r = self.client.get(reverse("library:my_reservations"))
        self.assertRedirects(r, reverse("accounts:login") + "?next=" + reverse("library:my_reservations"))

    def test_admin_changes_role(self):
        self.client.force_login(self.admin)
        self.client.post(reverse("library:admin_user_update", args=[self.student.pk]),
                         {f"u{self.student.pk}-role": Role.objects.get(code="librarian").pk,
                          f"u{self.student.pk}-is_active": "on"})
        self.student.refresh_from_db()
        self.assertEqual(self.student.role.code, "librarian")

    def test_csv_report(self):
        book = make_book()
        services.create_reservation(self.student, book, TODAY())
        self.client.force_login(self.admin)
        d = TODAY().isoformat()
        r = self.client.get(reverse("library:report_csv"), {"date_from": d, "date_to": d})
        text = r.content.decode("utf-8-sig")
        self.assertEqual(len(text.strip().splitlines()), 2)
        self.assertIn("Database System Concepts", text)


class ConcurrencyTests(TransactionTestCase):
    """Бірнеше студент бір мезетте брондау жібергенде нақты MySQL-дегі мінез-құлық."""

    serialized_rollback = True  # рөлдер анықтамалығы (data migration) әр тесттен кейін қалпына келеді

    def run_parallel(self, book, users):
        barrier = threading.Barrier(len(users))
        results = []
        lock = threading.Lock()

        def worker(u):
            close_old_connections()
            barrier.wait()  # барлық ағын бір сәтте бастайды
            try:
                services.create_reservation(u, book, TODAY())
                outcome = "ok"
            except services.ReservationError as e:
                outcome = str(e)
            finally:
                connection.close()
            with lock:
                results.append(outcome)

        threads = [threading.Thread(target=worker, args=(u,)) for u in users]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        return results

    def test_single_copy_ten_students(self):
        book = make_book(copies=1)
        users = [make_user(f"c{i}@unilib.kz") for i in range(10)]
        results = self.run_parallel(book, users)
        self.assertEqual(results.count("ok"), 1)
        self.assertEqual(Reservation.objects.filter(status=Reservation.PENDING).count(), 1)
        self.assertEqual(BookCopy.objects.get().status, BookCopy.RESERVED)

    def test_three_copies_ten_students(self):
        book = make_book(copies=3)
        users = [make_user(f"d{i}@unilib.kz") for i in range(10)]
        results = self.run_parallel(book, users)
        self.assertEqual(results.count("ok"), 3)
        copies = set(Reservation.objects.values_list("copy_id", flat=True))
        self.assertEqual(len(copies), 3)  # әр дана тек бір студентке тиді

"""UniLib REST API тесттері.

FastAPI TestClient эндпоинттерді бөлек ағында (threadpool) орындайды, сондықтан
TransactionTestCase қолданылады: деректер нақты MySQL тестілік дерекқорына
жазылып, API ағынына көрінеді.
Іске қосу: python manage.py test api -v 2
"""
from datetime import timedelta

from django.test import TransactionTestCase
from django.utils import timezone
from fastapi.testclient import TestClient

from accounts.models import Role, User
from api.main import app
from library.models import Book, BookCopy, Category, Notification, Reservation

PW = "Stud2026!"


class ApiTests(TransactionTestCase):
    # Рөлдер деректік миграциямен жасалады: тест соңында ДҚ күйі қалпына келтіріледі
    serialized_rollback = True

    def setUp(self):
        roles = {c: Role.objects.get_or_create(code=c, defaults={"name": c})[0] for c in ("student", "librarian", "admin")}
        self.student = User.objects.create_user("s@unilib.kz", PW, first_name="Айгерім", last_name="Сапарова",
                                                student_id="20230001", group_name="ИТ-21", role=roles["student"])
        self.librarian = User.objects.create_user("l@unilib.kz", "Libr2026!", first_name="Сәуле",
                                                  last_name="Нұрғалиева", role=roles["librarian"])
        cat = Category.objects.create(name="Бағдарламалау")
        self.books = [Book.objects.create(title=f"Кітап {i}", year=2020 + i, category=cat) for i in range(1, 5)]
        for i, b in enumerate(self.books, 1):
            BookCopy.objects.create(book=b, inventory_number=f"INV-{i:04d}-001", shelf="А-1")
        self.c = TestClient(app)
        self.tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()

    def auth(self, email, pw):
        r = self.c.post("/api/auth/token", data={"username": email, "password": pw})
        self.assertEqual(r.status_code, 200, r.text)
        return {"Authorization": "Bearer " + r.json()["access_token"]}

    def reserve(self, h, book, day=None):
        return self.c.post("/api/reservations", json={"book_id": book.pk, "pickup_date": day or self.tomorrow}, headers=h)

    def test_token_and_me(self):
        h = self.auth("s@unilib.kz", PW)
        r = self.c.get("/api/auth/me", headers=h)
        self.assertEqual(r.json()["role"], "student")

    def test_wrong_password_401(self):
        r = self.c.post("/api/auth/token", data={"username": "s@unilib.kz", "password": "qate"})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["detail"], "Email немесе құпиясөз қате.")

    def test_protected_without_token_401(self):
        self.assertEqual(self.c.get("/api/reservations/my").status_code, 401)

    def test_catalog_search_and_detail(self):
        r = self.c.get("/api/books", params={"q": "Кітап 2"})
        self.assertEqual(r.json()["total"], 1)
        d = self.c.get(f"/api/books/{self.books[0].pk}").json()
        self.assertEqual(len(d["copies"]), 1)
        self.assertEqual(self.c.get("/api/books/99999").status_code, 404)

    def test_reservation_created_and_copy_locked(self):
        r = self.reserve(self.auth("s@unilib.kz", PW), self.books[0])
        self.assertEqual(r.status_code, 201, r.text)
        self.assertEqual(r.json()["status"], "pending")
        self.assertEqual(BookCopy.objects.get(book=self.books[0]).status, BookCopy.RESERVED)
        self.assertTrue(Notification.objects.filter(user=self.student, kind="reservation_created").exists())

    def test_pickup_window_rule(self):
        far = (timezone.localdate() + timedelta(days=30)).isoformat()
        r = self.reserve(self.auth("s@unilib.kz", PW), self.books[0], far)
        self.assertEqual(r.status_code, 400)

    def test_max_three_active(self):
        h = self.auth("s@unilib.kz", PW)
        for b in self.books[:3]:
            self.assertEqual(self.reserve(h, b).status_code, 201)
        r = self.reserve(h, self.books[3])
        self.assertEqual(r.status_code, 400)
        self.assertIn("3 брондаудан", r.json()["detail"])

    def test_student_cannot_use_librarian_api(self):
        self.assertEqual(self.c.get("/api/librarian/reservations", headers=self.auth("s@unilib.kz", PW)).status_code, 403)

    def test_full_cycle_confirm_issue_return(self):
        rid = self.reserve(self.auth("s@unilib.kz", PW), self.books[0]).json()["id"]
        h = self.auth("l@unilib.kz", "Libr2026!")
        self.assertEqual(self.c.post(f"/api/librarian/reservations/{rid}/confirm", headers=h).json()["status"], "confirmed")
        b = self.c.post(f"/api/librarian/reservations/{rid}/issue", headers=h)
        self.assertEqual(b.status_code, 201)
        self.assertEqual(BookCopy.objects.get(book=self.books[0]).status, BookCopy.BORROWED)
        back = self.c.post(f"/api/librarian/borrowings/{b.json()['id']}/return", headers=h).json()
        self.assertIsNotNone(back["returned_at"])
        self.assertEqual(BookCopy.objects.get(book=self.books[0]).status, BookCopy.AVAILABLE)

    def test_reject_requires_reason(self):
        rid = self.reserve(self.auth("s@unilib.kz", PW), self.books[0]).json()["id"]
        h = self.auth("l@unilib.kz", "Libr2026!")
        self.assertEqual(self.c.post(f"/api/librarian/reservations/{rid}/reject", json={"reason": "иә"}, headers=h).status_code, 422)
        r = self.c.post(f"/api/librarian/reservations/{rid}/reject", json={"reason": "Дана жөндеуде"}, headers=h)
        self.assertEqual(r.json()["status"], "rejected")
        self.assertEqual(Reservation.objects.get(pk=rid).copy.status, BookCopy.AVAILABLE)

    def test_register_validation_and_success(self):
        bad = self.c.post("/api/auth/register", json={"last_name": "Т", "first_name": "Т", "email": "s@unilib.kz",
                                                       "student_id": "12", "group_name": "ИТ", "password": "12345678"})
        self.assertEqual(bad.status_code, 422)
        fields = {e["loc"][-1] for e in bad.json()["detail"]}
        self.assertTrue({"email", "student_id", "password"} <= fields)
        ok = self.c.post("/api/auth/register", json={"last_name": "Омаров", "first_name": "Нұрсұлтан",
                                                      "email": "new@unilib.kz", "student_id": "20239999",
                                                      "group_name": "ПМ-23", "password": "Kitapxana2026"})
        self.assertEqual(ok.status_code, 201, ok.text)
        self.assertEqual(ok.json()["role"], "student")

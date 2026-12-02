# UniLib — университет кітапханасында кітап брондау жүйесі

Курстық жоба. Django 5.2 LTS + MySQL 8 + Bootstrap 5.

## Браузердегі демо

[index.html](index.html) файлын жүктеп алып, браузерде ашыңыз. Демо деректерді браузерде сақтайды. «FastAPI» бөлімінде API сұраулары браузерде модельденеді.

Серверді іске қосқан соң нақты сұрауларды [Swagger UI](http://127.0.0.1:8001/api/docs) арқылы жіберуге болады. [Swagger UI](screenshots/fastapi_swagger.png) және [сұрау нәтижесі](screenshots/fastapi_execute.png) скриншоттары репозиторийде берілген.

## Орнату
```bash
# 1. MySQL-де дерекқор мен пайдаланушы құру
mysql -u root -p -e "CREATE DATABASE library_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'library'@'localhost' IDENTIFIED BY 'Library2026!';
GRANT ALL ON library_db.* TO 'library'@'localhost'; GRANT ALL ON test_library_db.* TO 'library'@'localhost';"
# 2. Уақыт белдеулері кестелерін жүктеу (статистикадағы айлық топтау үшін қажет)
mysql_tzinfo_to_sql /usr/share/zoneinfo | mysql -u root -p mysql     # Windows: timezone_posix.sql жүктеңіз
# 3. Python ортасы
python -m venv venv && venv\Scripts\activate    # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # демо-деректер
# db/library_db_demo.sql — домендік 10 кестенің құрылымы мен демо-деректері (phpMyAdmin / Workbench-те қарау үшін)
python manage.py runserver
```
Сайт: http://127.0.0.1:8000 · Django admin: /django-admin/

## Демо-аккаунттар
| Рөлі | Email | Құпиясөз |
|---|---|---|
| Әкімші | admin@unilib.kz | Admin2026! |
| Кітапханашы | librarian@unilib.kz | Libr2026! |
| Студент | student@unilib.kz | Stud2026! |

## REST API (FastAPI)
`api/` пакеті — FastAPI негізіндегі REST API. Ол Django-мен бір дерекқорды, бір модельдерді және `library/services.py` бизнес-логикасын пайдаланады: брондау ережелері (3 белсенді брондау, 7 күндік алу терезесі, `SELECT … FOR UPDATE SKIP LOCKED`) веб-интерфейсте де, API-де де бірдей орындалады.

```bash
python manage.py runserver                    # веб-қосымша: http://127.0.0.1:8000
uvicorn api.main:app --reload --port 8001     # API (екінші терминалда)
```
Swagger UI: http://127.0.0.1:8001/api/docs · ReDoc: http://127.0.0.1:8001/api/redoc

Аутентификация — OAuth2 password flow және JWT (HS256, 60 минут). Swagger-де «Authorize» батырмасын басып, демо-аккаунт email-і мен құпиясөзін енгізіңіз.

| Әдіс | Жол | Рөл | Сипаттамасы |
|---|---|---|---|
| POST | /api/auth/token | — | JWT токенін алу |
| POST | /api/auth/register | — | Студентті тіркеу |
| GET | /api/auth/me | кез келген | Ағымдағы пайдаланушы |
| GET | /api/categories | — | Санаттар |
| GET | /api/books | — | Іздеу, сүзу, сұрыптау, беттеу |
| GET | /api/books/{id} | — | Кітап карточкасы мен даналары |
| POST | /api/reservations | студент | Кітапты брондау |
| GET | /api/reservations/my | кез келген | Менің брондауларым |
| POST | /api/reservations/{id}/cancel | кез келген | Брондаудан бас тарту |
| GET | /api/notifications | кез келген | Хабарламалар |
| POST | /api/notifications/read-all | кез келген | Барлығын оқылды деп белгілеу |
| GET | /api/librarian/reservations | кітапханашы | Брондаулар (мәртебе бойынша) |
| POST | /api/librarian/reservations/{id}/confirm | кітапханашы | Растау |
| POST | /api/librarian/reservations/{id}/reject | кітапханашы | Қабылдамау (себебімен) |
| POST | /api/librarian/reservations/{id}/issue | кітапханашы | Кітапты беру |
| GET | /api/librarian/borrowings | кітапханашы | Оқырмандағы кітаптар |
| POST | /api/librarian/borrowings/{id}/return | кітапханашы | Кітапты қабылдау |
| GET | /api/admin/stats | әкімші | Статистика |

## Жоспарланған тапсырмалар (cron)
```
5 0 * * *  cd /srv/unilib && venv/bin/python manage.py expire_reservations
0 9 * * *  cd /srv/unilib && venv/bin/python manage.py send_reminders
```

## Тесттер
`python manage.py test -v 2` — 32 тест: веб-қосымшаның 21 тесті (оның ішінде нақты MySQL-де қатар брондау тесті) және REST API-дің 11 тесті (`api/tests.py`).

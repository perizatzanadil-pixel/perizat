# UniLib — университет кітапханасында кітап брондау жүйесі

[UniLib.html](UniLib.html) — браузерде ашылатын дербес демо-нұсқа. Файлды жүктеп алып, браузерде ашыңыз.

Курстық жоба. Django 5.2 LTS + MySQL 8 + Bootstrap 5.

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

## Жоспарланған тапсырмалар (cron)
```
5 0 * * *  cd /srv/unilib && venv/bin/python manage.py expire_reservations
0 9 * * *  cd /srv/unilib && venv/bin/python manage.py send_reminders
```

## Тесттер
`python manage.py test -v 2` — 21 тест, оның ішінде нақты MySQL-де қатар брондау тесті.

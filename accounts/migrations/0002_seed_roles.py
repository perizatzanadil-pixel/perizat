from django.db import migrations

ROLES = [
    ("student", "Студент", "Каталогты қарайды, кітап брондайды, өз брондауларын басқарады"),
    ("librarian", "Кітапханашы", "Кітап қорын жүргізеді, брондауларды растайды, кітап береді және қабылдайды"),
    ("admin", "Әкімші", "Пайдаланушылар мен рөлдерді басқарады, статистика мен есептерді қарайды"),
]


def seed(apps, schema_editor):
    Role = apps.get_model("accounts", "Role")
    for code, name, desc in ROLES:
        Role.objects.update_or_create(code=code, defaults={"name": name, "description": desc})


def unseed(apps, schema_editor):
    apps.get_model("accounts", "Role").objects.filter(code__in=[r[0] for r in ROLES]).delete()


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(seed, unseed)]

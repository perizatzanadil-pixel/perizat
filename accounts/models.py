from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import RegexValidator
from django.db import models


class Role(models.Model):
    """Рөлдер анықтамалығы: student, librarian, admin."""
    STUDENT, LIBRARIAN, ADMIN = "student", "librarian", "admin"

    code = models.CharField("коды", max_length=20, unique=True)
    name = models.CharField("атауы", max_length=50)
    description = models.CharField("сипаттамасы", max_length=255, blank=True)

    class Meta:
        db_table = "roles"
        verbose_name = "рөл"
        verbose_name_plural = "рөлдер"

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create(self, email, password, **extra):
        if not email:
            raise ValueError("Email міндетті")
        email = self.normalize_email(email).lower()
        extra.setdefault("username", email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("role", Role.objects.get(code=Role.STUDENT))
        return self._create(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True, role=Role.objects.get(code=Role.ADMIN))
        return self._create(email, password, **extra)


class User(AbstractUser):
    """Жүйе пайдаланушысы. Кіру логині — email."""
    email = models.EmailField("email", unique=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="users", verbose_name="рөлі")
    student_id = models.CharField(
        "оқу билетінің нөмірі", max_length=12, unique=True, null=True, blank=True,
        validators=[RegexValidator(r"^\d{6,12}$", "Нөмір 6–12 цифрдан тұруы тиіс")])
    group_name = models.CharField("тобы", max_length=30, blank=True)
    phone = models.CharField("телефон", max_length=12, blank=True,
                             validators=[RegexValidator(r"^\+7\d{10}$", "Формат: +7XXXXXXXXXX")])

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
    objects = UserManager()

    class Meta:
        db_table = "users"
        verbose_name = "пайдаланушы"
        verbose_name_plural = "пайдаланушылар"

    def __str__(self):
        return self.get_full_name() or self.email

    @property
    def role_code(self):
        return self.role.code if self.role_id else None

    @property
    def is_librarian(self):
        return self.role_code in (Role.LIBRARIAN, Role.ADMIN)

    @property
    def is_library_admin(self):
        return self.role_code == Role.ADMIN

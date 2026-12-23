from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Role, User


@admin.register(User)
class UniUserAdmin(UserAdmin):
    list_display = ("email", "last_name", "first_name", "role", "group_name", "is_active")
    list_filter = ("role", "is_active")
    ordering = ("email",)
    fieldsets = UserAdmin.fieldsets + (("Кітапхана", {"fields": ("role", "student_id", "group_name", "phone")}),)


admin.site.register(Role)

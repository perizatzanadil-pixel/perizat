from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("library.urls")),
]

handler403 = "library.errors.forbidden"
handler404 = "library.errors.not_found"

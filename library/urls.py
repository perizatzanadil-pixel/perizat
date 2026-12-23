from django.urls import path

from . import views

app_name = "library"
urlpatterns = [
    path("", views.home, name="home"),
    path("books/", views.catalog, name="catalog"),
    path("books/<int:pk>/", views.book_detail, name="book"),
    path("books/<int:pk>/cover.svg", views.cover, name="cover"),
    path("books/<int:pk>/reserve/", views.reserve, name="reserve"),
    path("me/", views.profile, name="profile"),
    path("me/notifications/read/", views.mark_read, name="mark_read"),
    path("me/reservations/", views.my_reservations, name="my_reservations"),
    path("me/reservations/<int:pk>/cancel/", views.cancel, name="cancel"),
    path("panel/librarian/", views.librarian_panel, name="librarian"),
    path("panel/reservations/<int:pk>/<str:action>/", views.reservation_action, name="reservation_action"),
    path("panel/borrowings/<int:pk>/return/", views.return_book, name="return_book"),
    path("panel/books/", views.manage_books, name="manage_books"),
    path("panel/books/new/", views.book_edit, name="book_new"),
    path("panel/books/<int:pk>/edit/", views.book_edit, name="book_edit"),
    path("panel/books/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("panel/books/<int:pk>/copies/", views.copies, name="copies"),
    path("panel/copies/<int:pk>/status/", views.copy_status, name="copy_status"),
    path("panel/admin/users/", views.admin_users, name="admin_users"),
    path("panel/admin/users/<int:pk>/", views.admin_user_update, name="admin_user_update"),
    path("panel/stats/", views.stats, name="stats"),
    path("panel/stats/report.csv", views.report_csv, name="report_csv"),
]

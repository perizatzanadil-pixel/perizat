from django.contrib import admin

from .models import Author, Book, BookAuthor, BookCopy, Borrowing, Category, Notification, Reservation


class BookAuthorInline(admin.TabularInline):
    model = BookAuthor
    extra = 1


class CopyInline(admin.TabularInline):
    model = BookCopy
    extra = 0


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "year", "language")
    search_fields = ("title", "isbn", "authors__full_name")
    list_filter = ("category", "language")
    inlines = [BookAuthorInline, CopyInline]


admin.site.register([Category, Author, BookCopy, Reservation, Borrowing, Notification])

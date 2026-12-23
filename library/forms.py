from datetime import timedelta

from django import forms
from django.conf import settings
from django.utils import timezone

from .models import Author, Book, BookAuthor, BookCopy


class ReserveForm(forms.Form):
    pickup_date = forms.DateField(label="Кітапты алу күні",
                                  widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}))

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        today = timezone.localdate()
        w = self.fields["pickup_date"].widget.attrs
        w["min"] = today.isoformat()
        w["max"] = (today + timedelta(days=settings.LIBRARY_POLICY["PICKUP_WINDOW_DAYS"])).isoformat()
        self.initial.setdefault("pickup_date", (today + timedelta(days=1)).isoformat())


class BookForm(forms.ModelForm):
    authors_text = forms.CharField(label="Авторлары (үтір арқылы, ретімен)", max_length=500)

    class Meta:
        model = Book
        fields = ["title", "authors_text", "category", "isbn", "publisher", "year", "pages", "language", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        if self.instance.pk:
            self.initial["authors_text"] = self.instance.authors_line
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "form-select" if isinstance(f.widget, forms.Select) else "form-control")

    def clean_authors_text(self):
        names = [" ".join(n.split()) for n in self.cleaned_data["authors_text"].split(",")]
        names = [n for n in names if n]
        if not names:
            raise forms.ValidationError("Кемінде бір автор көрсетіңіз.")
        if len(set(n.lower() for n in names)) != len(names):
            raise forms.ValidationError("Авторлар тізімінде қайталау бар.")
        return names

    def save(self, commit=True):
        book = super().save(commit=True)
        BookAuthor.objects.filter(book=book).delete()
        for pos, name in enumerate(self.cleaned_data["authors_text"], start=1):
            author, _ = Author.objects.get_or_create(full_name=name)
            BookAuthor.objects.create(book=book, author=author, position=pos)
        return book


class AddCopiesForm(forms.Form):
    count = forms.IntegerField(label="Қосылатын даналар саны", min_value=1, max_value=50,
                               widget=forms.NumberInput(attrs={"class": "form-control"}))
    shelf = forms.CharField(label="Сөре", max_length=20, required=False,
                            widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "мысалы, А-12"}))


class CopyStatusForm(forms.Form):
    """Кітапханашы қолмен тек «сөреде / жөндеуде / жоғалған» күйлерін қоя алады.

    «брондалған» және «оқырманда» күйлерін тек брондау мен беру операциялары өзгертеді.
    """
    status = forms.ChoiceField(choices=[(BookCopy.AVAILABLE, "сөреде"), (BookCopy.REPAIR, "жөндеуде"),
                                        (BookCopy.LOST, "жоғалған")],
                               widget=forms.Select(attrs={"class": "form-select form-select-sm"}))


class ReportForm(forms.Form):
    date_from = forms.DateField(label="Басы", widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}))
    date_to = forms.DateField(label="Соңы", widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}))

    def clean(self):
        data = super().clean()
        if data.get("date_from") and data.get("date_to") and data["date_from"] > data["date_to"]:
            raise forms.ValidationError("Кезеңнің басы соңынан кейін болмауы тиіс.")
        return data

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Role, User


class BootstrapMixin:
    def _style(self):
        for f in self.fields.values():
            css = "form-select" if isinstance(f.widget, forms.Select) else "form-control"
            f.widget.attrs.setdefault("class", css)


class RegisterForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ["last_name", "first_name", "email", "student_id", "group_name", "phone"]
        labels = {"last_name": "Тегі", "first_name": "Аты"}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for name in ("last_name", "first_name", "student_id", "group_name"):
            self.fields[name].required = True
        self.fields["password1"].label = "Құпиясөз"
        self.fields["password2"].label = "Құпиясөзді қайталаңыз"
        self.fields["password1"].help_text = "Кемінде 8 таңба, тек цифрдан тұрмауы тиіс."
        self.fields["password2"].help_text = ""
        self._style()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Бұл email бойынша пайдаланушы тіркелген.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email
        user.role = Role.objects.get(code=Role.STUDENT)
        if commit:
            user.save()
        return user


class LoginForm(BootstrapMixin, AuthenticationForm):
    error_messages = {
        "invalid_login": "Email немесе құпиясөз қате.",
        "inactive": "Аккаунт бұғатталған. Кітапхана әкімшісіне хабарласыңыз.",
    }

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["username"].label = "Email"
        self.fields["password"].label = "Құпиясөз"
        self._style()


class RoleForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["role", "is_active"]
        labels = {"is_active": "Белсенді"}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["role"].widget.attrs["class"] = "form-select form-select-sm"
        self.fields["is_active"].widget.attrs["class"] = "form-check-input"

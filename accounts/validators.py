"""Құпиясөз валидаторлары: Django-ның стандартты тексерістері қазақша хабарламамен."""
from django.contrib.auth import password_validation as pv
from django.core.exceptions import ValidationError


class MinimumLengthValidator(pv.MinimumLengthValidator):
    def validate(self, password, user=None):
        if len(password) < self.min_length:
            raise ValidationError(f"Құпиясөз тым қысқа: кемінде {self.min_length} таңба болуы тиіс.",
                                  code="password_too_short")

    def get_help_text(self):
        return f"Кемінде {self.min_length} таңба."


class CommonPasswordValidator(pv.CommonPasswordValidator):
    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError:
            raise ValidationError("Бұл құпиясөз тым көп тараған, оны оңай табуға болады.", code="password_too_common")

    def get_help_text(self):
        return "Көп тараған құпиясөздерге тыйым салынған."


class NumericPasswordValidator(pv.NumericPasswordValidator):
    def validate(self, password, user=None):
        if password.isdigit():
            raise ValidationError("Құпиясөз тек цифрдан тұрмауы тиіс.", code="password_entirely_numeric")

    def get_help_text(self):
        return "Тек цифрдан тұрмауы тиіс."


class UserAttributeSimilarityValidator(pv.UserAttributeSimilarityValidator):
    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError:
            raise ValidationError("Құпиясөз жеке деректеріңізге (аты, email) тым ұқсас.", code="password_too_similar")

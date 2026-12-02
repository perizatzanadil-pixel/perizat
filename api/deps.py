"""Ортақ тәуелділіктер: ДҚ қосылымы, JWT аутентификациясы және рөлдерді тексеру."""
from datetime import datetime, timedelta, timezone as dt_tz

import jwt
from django.conf import settings
from django.db import close_old_connections
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from accounts.models import Role, User

ALGORITHM = "HS256"
TOKEN_MINUTES = int(getattr(settings, "API_TOKEN_MINUTES", 60))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")


def db_session():
    """Әр сұраныстың алдында және соңында ескірген ДҚ қосылымдарын жабады
    (Django-ның request_started / request_finished сигналдарының баламасы)."""
    close_old_connections()
    try:
        yield
    finally:
        close_old_connections()


def create_access_token(user: User) -> str:
    now = datetime.now(dt_tz.utc)
    payload = {"sub": str(user.pk), "role": user.role_code, "iat": now, "exp": now + timedelta(minutes=TOKEN_MINUTES)}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme), _=Depends(db_session)) -> User:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Токен жарамсыз немесе мерзімі өткен.",
                                 headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        user = User.objects.select_related("role").get(pk=int(payload["sub"]), is_active=True)
    except (jwt.PyJWTError, KeyError, ValueError, User.DoesNotExist):
        raise unauthorized
    return user


def require_roles(*codes):
    """Веб-интерфейстегі role_required декораторымен бірдей ереже:
    кітапханашыға ашық әрекеттер әкімшіге де ашық."""
    allowed = set(codes) | ({Role.ADMIN} if Role.LIBRARIAN in codes else set())

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role_code not in allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Бұл әрекетке құқығыңыз жоқ.")
        return user
    return checker

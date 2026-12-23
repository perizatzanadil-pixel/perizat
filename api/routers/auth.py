"""Аутентификация: JWT токенін алу, тіркелу, ағымдағы пайдаланушы."""
from django.contrib.auth import authenticate
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from accounts.forms import RegisterForm
from accounts.models import User

from .. import schemas
from ..deps import TOKEN_MINUTES, create_access_token, db_session, get_current_user
from ..serializers import user_out

router = APIRouter(prefix="/auth", tags=["Аутентификация"])


@router.post("/token", response_model=schemas.Token, summary="Жүйеге кіру (JWT токенін алу)",
             responses={401: {"model": schemas.Message}})
def login(form: OAuth2PasswordRequestForm = Depends(), _=Depends(db_session)):
    """OAuth2 password flow: `username` өрісіне email, `password` өрісіне құпиясөз жазылады."""
    user = authenticate(username=form.username.strip().lower(), password=form.password)
    if user is None:
        # Веб-интерфейстегідей: қай өрістің қате екені айтылмайды
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email немесе құпиясөз қате.",
                            headers={"WWW-Authenticate": "Bearer"})
    return schemas.Token(access_token=create_access_token(user), expires_in=TOKEN_MINUTES * 60, role=user.role_code)


@router.post("/register", response_model=schemas.UserOut, status_code=201, summary="Студентті тіркеу",
             responses={422: {"description": "Өрістердің тексеру қателері"}})
def register(data: schemas.RegisterIn, _=Depends(db_session)):
    """Веб-нысандағы RegisterForm қайта қолданылады: құпиясөз саясатының 4 валидаторы
    және email, оқу билеті нөмірінің бірегейлігі API-де де тексеріледі."""
    form = RegisterForm(data={**data.model_dump(exclude={"password"}), "password1": data.password,
                              "password2": data.password})
    if not form.is_valid():
        errors = [{"loc": ["body", "password" if k in ("password1", "password2") else k], "msg": m, "type": "value_error"}
                  for k, msgs in form.errors.items() for m in msgs]
        raise HTTPException(422, errors)
    return user_out(form.save())


@router.get("/me", response_model=schemas.UserOut, summary="Ағымдағы пайдаланушы")
def me(user: User = Depends(get_current_user)):
    return user_out(user)

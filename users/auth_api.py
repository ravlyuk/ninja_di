from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from ninja import Router, Schema
from ninja.errors import HttpError
from ninja_jwt.tokens import RefreshToken

from users.schemas import AuthInput, RegisterInput, TokenResponse
from users.tasks import send_welcome_email

router = Router(tags=["Auth"])


@router.post("/login", response=TokenResponse)
def login(request, payload: AuthInput):
    user = User.objects.filter(username=payload.username).first()
    if not user or not user.check_password(payload.password):
        raise HttpError(401, "Invalid credentials")

    refresh = RefreshToken.for_user(user)
    return TokenResponse(
        access=str(refresh.access_token),
        refresh=str(refresh),
    )


@router.post("/register", response=TokenResponse)
def register(request, payload: RegisterInput):
    if User.objects.filter(username=payload.username).exists():
        raise HttpError(400, "Username already exists")

    user = User.objects.create(
        username=payload.username,
        password=make_password(payload.password),
        email=payload.email,
    )

    send_welcome_email.delay(username=user.username, email=user.email)

    refresh = RefreshToken.for_user(user)
    return TokenResponse(
        access=str(refresh.access_token),
        refresh=str(refresh),
        message="Ви успішно зареєструвалися! Ласкаво просимо!",
    )


@router.post("/refresh", response=TokenResponse)
def refresh(request, payload: Schema):
    try:
        refresh = RefreshToken(payload.refresh)
        return TokenResponse(
            access=str(refresh.access_token),
            refresh=str(refresh),
        )
    except Exception:
        raise HttpError(401, "Invalid or expired refresh token")

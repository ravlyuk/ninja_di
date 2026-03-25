from django.contrib.auth.models import User
from ninja import Router, Schema
from users.auth import JWTAuth
from ninja.errors import HttpError

router = Router(tags=["Users"], auth=JWTAuth())


class UserOutput(Schema):
    id: int
    username: str


@router.get("/me", response=UserOutput)
def get_me(request):
    """Отримати поточного користувача"""
    return request.auth


@router.get("/", response=list[UserOutput])
def list_users(request):
    """Отримати список всіх користувачів"""
    return User.objects.all()


@router.get("/{user_id}", response=UserOutput)
def get_user(request, user_id: int):
    """Отримати одного користувача за ID"""
    user = User.objects.filter(id=user_id).first()
    if not user:
        raise HttpError(404, "Користувача не знайдено")
    return user

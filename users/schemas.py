from ninja import Schema


class AuthInput(Schema):
    username: str
    password: str


class RegisterInput(Schema):
    username: str
    password: str
    email: str


class TokenResponse(Schema):
    access: str
    refresh: str

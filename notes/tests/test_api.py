# test_api.py
import pytest
from dishka import Provider, Scope, provide, make_container
from ninja.testing import TestClient

from notes import api
from notes.api import router
from notes.di import NoteProvider
from notes.services import EmailClient


class FakeEmailClient(EmailClient):
    def __init__(self):
        self.sent_emails = []

    def send_notification(self, title: str):
        self.sent_emails.append(title)
        print(f"[MOCK]: Letter intercepted! Title: {title}")


class MockProvider(Provider):
    @provide(scope=Scope.APP)
    def get_email_client(self) -> EmailClient:
        return FakeEmailClient()


@pytest.fixture(autouse=True)
def setup_test_container():
    test_container = make_container(NoteProvider(), MockProvider())

    original_container = api.container
    api.container = test_container

    yield

    api.container = original_container


@pytest.fixture
def auth_headers(user):
    from ninja_jwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    return {"Authorization": f"Bearer {refresh.access_token}"}


@pytest.fixture
def other_user(db):
    from django.contrib.auth.models import User
    return User.objects.create_user(username="otheruser", password="testpass123")


@pytest.fixture
def moderator_user(db):
    from django.contrib.auth.models import User
    return User.objects.create_user(username="moderator", password="testpass123", is_staff=True)


def make_auth_headers(user):
    from ninja_jwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    return {"Authorization": f"Bearer {refresh.access_token}"}


@pytest.mark.django_db
def test_create_note_uses_fake_email(user, auth_headers):
    client = TestClient(router)

    payload = {"title": "Secret plan", "content": "Buy more bitcoin"}

    response = client.post("/", json=payload, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["title"] == "Secret plan"

    fake_email = api.container.get(EmailClient)

    assert len(fake_email.sent_emails) == 1
    assert fake_email.sent_emails[0] == "Secret plan"


@pytest.mark.django_db
def test_author_can_update_own_note(user, auth_headers):
    from notes.models import Note
    note = Note.objects.create(author=user, title="Original", content="Old content")

    client = TestClient(router)
    response = client.patch(f"/{note.id}", json={"title": "Updated"}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["title"] == "Updated"


@pytest.mark.django_db
def test_moderator_can_update_any_note(user, moderator_user):
    from notes.models import Note
    note = Note.objects.create(author=user, title="Original", content="Old content")

    client = TestClient(router)
    mod_headers = make_auth_headers(moderator_user)
    response = client.patch(f"/{note.id}", json={"title": "Moderated"}, headers=mod_headers)

    assert response.status_code == 200
    assert response.json()["title"] == "Moderated"


@pytest.mark.django_db
def test_other_user_cannot_update_note(user, other_user):
    from notes.models import Note
    note = Note.objects.create(author=user, title="Original", content="Old content")

    client = TestClient(router)
    other_headers = make_auth_headers(other_user)
    response = client.patch(f"/{note.id}", json={"title": "Hacked"}, headers=other_headers)

    assert response.status_code == 403

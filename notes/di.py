# notes/di.py
from dishka import Provider, Scope, make_container, provide

from notes.services import EmailClient, NoteService


class NoteProvider(Provider):
    # 1. Пояснюємо контейнеру, як створити EmailClient
    @provide(scope=Scope.APP)
    def get_email_client(self) -> EmailClient:
        return EmailClient()

    # 2. Dishka автоматично знайде get_email_client і передасть його сюди!
    @provide(scope=Scope.APP)
    def get_note_service(self, email_client: EmailClient) -> NoteService:
        return NoteService(email_client=email_client)


container = make_container(NoteProvider())

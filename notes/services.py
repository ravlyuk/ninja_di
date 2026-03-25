from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied

from notes.models import Note


class EmailClient:
    """Сервіс для відправки листів (симуляція — замінено Celery-задачею)"""

    def send_notification(self, title: str):
        print(f"📧 [EMAIL ВІДПРАВЛЕНО]: Створено нову нотатку '{title}'")


class NoteService:
    def __init__(self, email_client: EmailClient):
        self.email_client = email_client

    def create_note(self, author: User, title: str, content: str, image=None) -> Note:
        from notes.tasks import generate_thumbnails

        note = Note.objects.create(
            author=author, title=title, content=content, image=image
        )

        self.email_client.send_notification(title)

        if note.image:
            generate_thumbnails.delay(note.pk)

        return note

    def update_note(self, note_id: int, update_data: dict, user: User) -> Note | None:
        from notes.tasks import generate_thumbnails

        note = self.get_note_by_id(note_id=note_id)
        if not note:
            return None

        if note.author != user and not user.is_staff:
            raise PermissionDenied("У вас немає прав для редагування цієї нотатки")

        image_updated = "image" in update_data

        for key, value in update_data.items():
            setattr(note, key, value)

        note.save()

        if image_updated and note.image:
            print(f"[DEBUG] Calling generate_thumbnails.delay(note_id={note.pk})")
            generate_thumbnails.delay(note_id=note.pk)

        return note

    @staticmethod
    def delete_note(note_id: int, user: User) -> bool:
        note = Note.objects.filter(id=note_id).first()
        if not note:
            return False

        if user.is_superuser or note.author == user:
            note.delete()
            return True

        raise PermissionDenied("У вас немає прав для видалення цієї нотатки")

    @staticmethod
    def get_all_notes(user: User):
        return Note.objects.filter(author=user).order_by("-created_at")

    @staticmethod
    def get_all_public_notes():
        return Note.objects.filter(private=False).order_by("-created_at")

    @staticmethod
    def get_note_by_id(note_id: int) -> Note | None:
        return Note.objects.filter(id=note_id).first()

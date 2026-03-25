from django.core.exceptions import PermissionDenied
from django.views.decorators.cache import cache_page
from ninja import File, Form, Router
from ninja.decorators import decorate_view
from ninja.errors import HttpError
from ninja.files import UploadedFile
from ninja.responses import Status

from notes.di import container
from notes.schemas import NoteCreateInput, NoteOutput, NoteUpdateInput
from notes.services import NoteService
from users.auth import JWTAuth

router = Router(tags=["Notes"], auth=JWTAuth())

_PUBLIC_NOTES_LIST_CACHE_SECONDS = 60 * 5


@router.post("/", response={201: NoteOutput})
def create_note(
    request,
    payload: NoteCreateInput,
    image: File[UploadedFile] = None,
):
    """
    Створити нову нотатку.
    Приймає текстові дані (title, content, private) та опціональне зображення.
    """
    service = container.get(NoteService)
    note = service.create_note(
        author=request.auth,
        title=payload.title,
        content=payload.content,
        image=image,
    )
    return Status(201, note)


@router.get("/public", response=list[NoteOutput])
@decorate_view(cache_page(_PUBLIC_NOTES_LIST_CACHE_SECONDS))
def list_public_notes(request):
    """
    Отримати список всіх публічних нотаток.
    Результат кешується для зменшення навантаження на базу даних.
    """
    service = container.get(NoteService)
    return service.get_all_public_notes()


@router.get("/", response=list[NoteOutput])
def list_notes(request):
    """
    Отримати список всіх нотаток поточного авторизованого користувача.
    Нотатки сортуються за датою створення (найновіші перші).
    """
    service = container.get(NoteService)
    return service.get_all_notes(user=request.user)


@router.get("/{note_id}", response=NoteOutput)
def get_note(request, note_id: int):
    """
    Отримати детальну інформацію про конкретну нотатку за її ID.
    Повертає 404 помилку, якщо нотатку не знайдено.
    """
    service = container.get(NoteService)
    note = service.get_note_by_id(note_id)

    if not note:
        raise HttpError(404, "Нотатку не знайдено")

    return note


@router.patch("/{note_id}", response={200: NoteOutput})
def update_note(
    request,
    note_id: int,
    payload: NoteUpdateInput = Form(...), 
    image: UploadedFile | None = File(None), 
):
    """
    Часткове оновлення нотатки (заголовок, текст, статус приватності або зображення).
    Тільки автор нотатки або адміністратор (staff) мають права на її редагування.
    Повертає 403 помилку при нестачі прав доступу.
    """
    service = container.get(NoteService)

    update_data = payload.dict(exclude_unset=True)
    if image:
        update_data["image"] = image

    try:
        note = service.update_note(note_id, update_data, user=request.auth)
    except PermissionDenied as e:
        raise HttpError(403, str(e))

    if not note:
        raise HttpError(404, "Нотатку не знайдено")

    return note


@router.delete("/{note_id}", response={204: None})
def delete_note(request, note_id: int):
    """
    Видалити існуючу нотатку.
    Тільки автор нотатки або суперкористувач (superuser) мають права на її видалення.
    Повертає код 204 у разі успіху.
    """
    service = container.get(NoteService)
    try:
        success = service.delete_note(note_id=note_id, user=request.auth)
    except PermissionDenied as e:
        raise HttpError(403, str(e))

    if not success:
        raise HttpError(404, "Нотатку не знайдено")

    return Status(204, None)

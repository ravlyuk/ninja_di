import io

from celery import shared_task
from django.core.files.base import ContentFile
from PIL import Image

THUMBNAIL_SIZES = {
    "small": (100, 100),
    "medium": (400, 400),
    "big": (800, 800),
}


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_thumbnails(self, note_id: int) -> None:
    """Generate small/medium/big thumbnails for a note's image."""
    print(f"[TASK] Starting generate_thumbnails for note_id={note_id}")
    from notes.models import Note

    try:
        note = Note.objects.select_related("author").get(pk=note_id)
        print(f"[TASK] Found note: {note.id}, image: {note.image}")
    except Note.DoesNotExist:
        print(f"[TASK] Note {note_id} does not exist")
        return

    if not note.image:
        return

    try:
        with Image.open(note.image.path) as img:
            img = img.convert("RGB")

            for size_name, dimensions in THUMBNAIL_SIZES.items():
                print(f"{size_name=}")
                print(f"{dimensions=}")
                thumb = img.copy()
                # Use a robust resampling filter that works across Pillow versions
                try:
                    resample_filter = Image.LANCZOS
                except AttributeError:
                    resample_filter = Image.Resampling.LANCZOS
                thumb.thumbnail(dimensions, resample_filter)

                buffer = io.BytesIO()
                thumb.save(buffer, format="JPEG", quality=85)
                buffer.seek(0)

                filename = f"{note.pk}_{note.author.username}_{size_name}_0000.jpg"
                field = getattr(note, f"image_{size_name}")
                field.save(filename, ContentFile(buffer.read()), save=False)

        note.save(update_fields=["image_small", "image_medium", "image_big"])

    except Exception as exc:
        raise self.retry(exc=exc)

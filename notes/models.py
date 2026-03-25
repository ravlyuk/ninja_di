import os

from django.contrib.auth.models import User
from django.db import models


def note_image_path(instance, filename):
    ext = filename.split(".")[-1]
    filename = f"{instance.pk}_{instance.author.username}.{ext}"
    return os.path.join("notes/images/", filename)


def _thumbnail_base_path(size: str, instance, ext="jpg"):
    return os.path.join(
        "notes/thumbnails/", f"{instance.pk}_{instance.author.username}_{size}.{ext}"
    )


def thumbnail_path_small(instance, filename):
    # explicit top-level function to avoid nested function import issues
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    return _thumbnail_base_path("small", instance, ext)


def thumbnail_path_medium(instance, filename):
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    return _thumbnail_base_path("medium", instance, ext)


def thumbnail_path_big(instance, filename):
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    return _thumbnail_base_path("big", instance, ext)


class Note(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notes")
    title = models.CharField(max_length=200, null=False)
    content = models.TextField(null=False)
    private = models.BooleanField(default=False, null=False)
    image = models.ImageField(upload_to=note_image_path, null=True, blank=True)
    image_small = models.ImageField(
        upload_to=thumbnail_path_small, null=True, blank=True
    )
    image_medium = models.ImageField(
        upload_to=thumbnail_path_medium, null=True, blank=True
    )
    image_big = models.ImageField(upload_to=thumbnail_path_big, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

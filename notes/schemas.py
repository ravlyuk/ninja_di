from ninja import ModelSchema, Schema

from notes.models import Note


class NoteCreateInput(Schema):
    title: str
    content: str
    private: bool = False


class NoteUpdateInput(Schema):
    title: str | None = None
    content: str | None = None
    private: bool | None = None


class NoteOutput(ModelSchema):
    class Meta:
        model = Note
        fields = [
            "id",
            "title",
            "content",
            "private",
            "image",
            "image_small",
            "image_medium",
            "image_big",
            "created_at",
            "author",
        ]

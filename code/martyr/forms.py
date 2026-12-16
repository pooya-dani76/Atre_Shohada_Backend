
from django import forms
from django.core.exceptions import ValidationError as DjangoValidationError

from gallery.models import GalleryMedia
from utils.validators import validate_gallery_file


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if not data:
            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        return [
            super(MultipleFileField, self).clean(file, initial)
            for file in data
        ]


class GalleryBulkUploadForm(forms.Form):

    media_type = forms.ChoiceField(
        label="نوع رسانه",
        choices=(
            ("image", "تصویر"),
            ("video", "ویدیو"),
            ("audio", "صوت"),
        ),
    )

    files = MultipleFileField(
        label="انتخاب فایل‌ها",
        required=True,
    )

    def clean(self):
        cleaned_data = super().clean()

        media_type = cleaned_data.get("media_type")
        files = cleaned_data.get("files", [])

        if media_type and files:
            errors = []

            for file in files:
                try:
                    validate_gallery_file(file, media_type)
                except (DjangoValidationError, ValueError) as exc:
                    if hasattr(exc, "messages"):
                        error_message = "، ".join(exc.messages)
                    else:
                        error_message = str(exc)

                    errors.append(f"{file.name}: {error_message}")

            if errors:
                raise forms.ValidationError(errors)

        return cleaned_data


class GalleryMediaAdminForm(forms.ModelForm):

    class Meta:
        model = GalleryMedia
        fields = (
            "title",
            "description",
            "order",
            "is_published",
        )

        labels = {
            "title": "عنوان رسانه",
            "description": "توضیحات",
            "order": "ترتیب نمایش",
            "is_published": "منتشر شده",
        }

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "vTextField",
                    "placeholder": "عنوان رسانه را وارد کنید",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "توضیحات رسانه",
                }
            ),
            "order": forms.NumberInput(
                attrs={
                    "min": 0,
                    "class": "vIntegerField",
                }
            ),
        }

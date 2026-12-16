from io import BytesIO
import os
from django.db import models
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError
from django_jalali.db import models as jmodels
from django.core.exceptions import ValidationError


class WebPImageModel(models.Model):
    """
    Abstract model for automatic WebP image conversion.

    - ImageField fields are converted automatically.
    - FileField fields must be explicitly listed in webp_file_fields.
    - Conversion can be conditional using should_convert_to_webp().
    """

    webp_file_fields = ()

    webp_quality = 88
    webp_method = 6

    class Meta:
        abstract = True

    def should_convert_to_webp(self, field_name):
        """
        Override this method to define conditional conversion.
        """
        return True

    def _convert_file_to_webp(self, file_field):
        """
        Convert an uploaded image to WebP.
        Returns a ContentFile.
        """

        try:
            file_field.open("rb")

            with Image.open(file_field) as image:

                image = ImageOps.exif_transpose(image)

                if image.mode not in ("RGB", "RGBA"):
                    image = image.convert(
                        "RGBA" if "A" in image.getbands()
                        else "RGB"
                    )

                output = BytesIO()

                image.save(
                    output,
                    format="WEBP",
                    quality=self.webp_quality,
                    method=self.webp_method
                )

                output.seek(0)

                filename = (
                    os.path.splitext(
                        os.path.basename(file_field.name)
                    )[0] + ".webp"
                )

                return ContentFile(
                    output.read(),
                    name=filename
                )

        except (OSError, ValueError, UnidentifiedImageError) as exc:
            raise ValidationError(
                "امکان تبدیل تصویر به WebP وجود ندارد."
            ) from exc

        finally:
            try:
                file_field.close()
            except Exception:
                pass

    def _get_webp_fields(self):
        """
        Find eligible image fields.
        """

        fields = []

        for field in self._meta.fields:

            if not isinstance(field, models.FileField):
                continue

            is_image_field = isinstance(
                field,
                models.ImageField
            )

            is_configured_file = (
                not is_image_field
                and field.name in self.webp_file_fields
            )

            if is_image_field or is_configured_file:
                fields.append(field)

        return fields

    def _convert_images_to_webp(self):
        """
        Convert only new or changed files.
        """

        converted_fields = []

        for field in self._get_webp_fields():

            field_name = field.name

            if not self.should_convert_to_webp(field_name):
                continue

            file_field = getattr(self, field_name)

            if not file_field:
                continue

            if file_field.name.lower().endswith(".webp"):
                continue

            # Skip conversion when the file hasn't changed.
            if self.pk:
                try:
                    old_file = type(self).objects.only(
                        field_name
                    ).get(pk=self.pk)

                    old_name = getattr(
                        old_file,
                        field_name
                    ).name

                    if old_name == file_field.name:
                        continue

                except type(self).DoesNotExist:
                    pass

            converted_file = self._convert_file_to_webp(
                file_field
            )

            setattr(
                self,
                field_name,
                converted_file
            )

            converted_fields.append(field_name)

        return converted_fields

    def prepare_images_for_save(self):
        """
        Prepare image fields before saving.

        Can be used with both save() and bulk_create().
        Returns converted field names.
        """
        return self._convert_images_to_webp()


    def save(self, *args, **kwargs):

        converted_fields = self.prepare_images_for_save()

        update_fields = kwargs.get("update_fields")

        if update_fields is not None and converted_fields:
            kwargs["update_fields"] = (
                set(update_fields) | set(converted_fields)
            )

        super().save(*args, **kwargs)


class TimeStamped(models.Model):
    created_at = jmodels.jDateTimeField(verbose_name="ایجاد شده در تاریخ", auto_now_add=True)
    updated_at = jmodels.jDateTimeField(verbose_name="به روز شده در تاریخ", auto_now=True)
 
    class Meta:
        abstract = True


class Publishable(models.Model):
    is_published = models.BooleanField(verbose_name="منتشر شده", default=True)
 
    class Meta:
        abstract = True


class Orderable(models.Model):
    order = models.PositiveSmallIntegerField(verbose_name="ترتیب", default=0)
    
    class Meta:
        abstract = True


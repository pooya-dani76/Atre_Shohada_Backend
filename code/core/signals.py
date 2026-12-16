
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from utils.abstracts import WebPImageModel


@receiver(
    post_delete,
    dispatch_uid="delete_webp_model_files_after_delete"
)
def delete_model_files(sender, instance, **kwargs):

    if not isinstance(sender, type):
        return

    if not issubclass(sender, WebPImageModel):
        return

    if sender._meta.abstract:
        return

    for field in sender._meta.concrete_fields:

        if not isinstance(field, models.FileField):
            continue

        file = getattr(instance, field.name, None)

        if file and file.name:
            file.delete(save=False)

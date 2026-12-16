from django.db import models
from martyr.models import Martyr
from utils.abstracts import Publishable, TimeStamped, Orderable, WebPImageModel
from django.db.models import Q
from utils.validators import validate_gallery_file


class MediaType(models.TextChoices):
    IMAGE = "image", "تصویر"
    VIDEO = "video", "ویدیو"
    AUDIO = "audio", "صوت"

class Gallery(Publishable, TimeStamped):
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name="عنوان نگارخانه")
    description = models.TextField(null=True, blank=True, verbose_name="توضیحات")
    martyr = models.OneToOneField(Martyr, on_delete=models.CASCADE, related_name="gallery", null=True, blank=True, verbose_name="شهید")

    class Meta:
        db_table = "galleries"
        verbose_name = "نگارخانه"
        verbose_name_plural = "نگارخانه‌ها"
        
    def __str__(self):
        return self.title


class GalleryMedia(Publishable, TimeStamped, Orderable, WebPImageModel):
    gallery = models.ForeignKey(Gallery, on_delete=models.CASCADE, related_name="media", verbose_name="نگارخانه")
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name="عنوان")
    description = models.TextField(null=True, blank=True, verbose_name="توضیحات")
    media_type = models.CharField(max_length=10, choices=MediaType.choices, verbose_name="نوع رسانه")
    file = models.FileField(upload_to="gallery_media/", verbose_name="فایل رسانه")

    class Meta:
        db_table = "gallery_media"
        verbose_name = "رسانه نگارخانه"
        verbose_name_plural = "رسانه‌های نگارخانه"
        ordering = ["order", "-created_at"]
        
    webp_file_fields = ("file",)
        

    def __str__(self):
        return self.title or self.get_media_type_display()  
    
    
    def clean(self):
        super().clean()

        if self.file and self.media_type:
            validate_gallery_file(self.file, self.media_type)
    
    
    def should_convert_to_webp(self, field_name):

        if field_name == "file":
            return self.media_type == MediaType.IMAGE

        return False
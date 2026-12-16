from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from martyr.models import Martyr
from .models import GalleryMedia
from .serializers import GalleryMediaSerializer
from .paginations import GalleryPagination
from .schema import gallery_schema



class BaseGalleryMediaAPIView(APIView):

    media_type = None
    is_main_gallery = False

    def get_queryset(self, martyr_id=None):
        queryset = GalleryMedia.objects.filter(is_published=True, gallery__is_published=True, media_type=self.media_type)

        if self.is_main_gallery:
            queryset = queryset.filter(gallery__martyr__isnull=True)

        else:
            martyr = get_object_or_404(Martyr, id=martyr_id, is_published=True)
            queryset = queryset.filter(gallery__martyr=martyr)
            
        return queryset.select_related("gallery", "gallery__martyr").order_by("order", "-created_at")


    def get(self, request, martyr_id=None):

        queryset = self.get_queryset(martyr_id)
        paginator = GalleryPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)

        serializer = GalleryMediaSerializer(page, many=True, context={"request": request})

        return paginator.get_paginated_response(serializer.data)




# ==========================================
# Main Gallery
# ==========================================

@gallery_schema(
    summary="دریافت تصاویر نگارخانه اصلی",
    description="دریافت تصاویر منتشرشده نگارخانه اصلی سایت به صورت صفحه‌بندی‌شده.",
    operation_id="main_gallery_images",
    media_type="image",
)
class MainGalleryImagesAPIView(BaseGalleryMediaAPIView):
    media_type = "image"
    is_main_gallery = True


@gallery_schema(
    summary="دریافت ویدیوهای نگارخانه اصلی",
    description="دریافت ویدیوهای منتشرشده نگارخانه اصلی سایت به صورت صفحه‌بندی‌شده.",
    operation_id="main_gallery_videos",
    media_type="video",
)
class MainGalleryVideosAPIView(BaseGalleryMediaAPIView):
    media_type = "video"
    is_main_gallery = True


@gallery_schema(
    summary="دریافت فایل‌های صوتی نگارخانه اصلی",
    description="دریافت فایل‌های صوتی منتشرشده نگارخانه اصلی سایت به صورت صفحه‌بندی‌شده.",
    operation_id="main_gallery_audios",
    media_type="audio",
)
class MainGalleryAudiosAPIView(BaseGalleryMediaAPIView):
    media_type = "audio"
    is_main_gallery = True


# ==========================================
# Martyr Gallery
# ==========================================

@gallery_schema(
    summary="دریافت تصاویر نگارخانه شهید",
    description="دریافت تصاویر منتشرشده متعلق به نگارخانه شهید موردنظر به صورت صفحه‌بندی‌شده.",
    operation_id="martyr_gallery_images",
    media_type="image",
    is_martyr=True,
)
class MartyrGalleryImagesAPIView(BaseGalleryMediaAPIView):
    media_type = "image"


@gallery_schema(
    summary="دریافت ویدیوهای نگارخانه شهید",
    description="دریافت ویدیوهای منتشرشده متعلق به نگارخانه شهید موردنظر به صورت صفحه‌بندی‌شده.",
    operation_id="martyr_gallery_videos",
    media_type="video",
    is_martyr=True,
)
class MartyrGalleryVideosAPIView(BaseGalleryMediaAPIView):
    media_type = "video"


@gallery_schema(
    summary="دریافت فایل‌های صوتی نگارخانه شهید",
    description="دریافت فایل‌های صوتی منتشرشده متعلق به نگارخانه شهید موردنظر به صورت صفحه‌بندی‌شده.",
    operation_id="martyr_gallery_audios",
    media_type="audio",
    is_martyr=True,
)
class MartyrGalleryAudiosAPIView(BaseGalleryMediaAPIView):
    media_type = "audio"


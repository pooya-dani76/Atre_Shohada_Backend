
from django.urls import path

from .views import (
    MainGalleryImagesAPIView,
    MainGalleryVideosAPIView,
    MainGalleryAudiosAPIView,

    MartyrGalleryImagesAPIView,
    MartyrGalleryVideosAPIView,
    MartyrGalleryAudiosAPIView,
)


urlpatterns = [
    # Main Gallery
    path("main/images/", MainGalleryImagesAPIView.as_view(), name="main-gallery-images"),
    path("main/videos/", MainGalleryVideosAPIView.as_view(), name="main-gallery-videos"),
    path("main/audios/", MainGalleryAudiosAPIView.as_view(), name="main-gallery-audios"),
    
    # Martyr Gallery
    path("martyr/<int:martyr_id>/images/", MartyrGalleryImagesAPIView.as_view(), name="martyr-gallery-images"),
    path("martyr/<int:martyr_id>/videos/", MartyrGalleryVideosAPIView.as_view(), name="martyr-gallery-videos"),
    path("martyr/<int:martyr_id>/audios/", MartyrGalleryAudiosAPIView.as_view(), name="martyr-gallery-audios"),
]

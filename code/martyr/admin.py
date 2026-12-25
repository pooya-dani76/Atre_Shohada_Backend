from django.contrib import admin, messages

# Registers the Jalali date widget for Django admin forms.
import django_jalali.admin as jadmin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path, reverse
from django.utils.html import format_html

from .models import Martyr, MartyrDispatchType, MartyrCategory
from gallery.models import Gallery, GalleryMedia
from .forms import GalleryBulkUploadForm, GalleryMediaAdminForm


@admin.register(MartyrDispatchType)
class MartyrDispatchTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "is_published")
    search_fields = ("name",)
    ordering = ("-created_at",)
    list_editable = ("is_published", )
    

@admin.register(MartyrCategory)
class MartyrCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "is_published")
    search_fields = ("name",)
    ordering = ("-created_at",)
    list_editable = ("is_published", )    

@admin.register(Martyr)
class MartyrAdmin(admin.ModelAdmin):

    search_fields = ("first_name", "last_name")

    list_display = (
        "full_name",
        "category",
        "dispatch_type",
        "is_published",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
        "updated_at",
        "id_image_preview",
        "cover_image_preview",
        "salavat_count",
    )

    list_editable = ("is_published", "category", "dispatch_type",)

    change_form_template = "admin/martyr/martyr/change_form.html"

    # --------------------------------------------------
    # Custom URLs
    # --------------------------------------------------

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "<path:object_id>/gallery/upload/",
                self.admin_site.admin_view(self.upload_gallery_media),
                name="martyr_martyr_gallery_upload",
            ),
            path(
                "<path:object_id>/gallery/<int:media_id>/edit/",
                self.admin_site.admin_view(self.edit_gallery_media),
                name="martyr_martyr_gallery_edit",
            ),
            path(
                "<path:object_id>/gallery/<int:media_id>/delete/",
                self.admin_site.admin_view(self.delete_gallery_media),
                name="martyr_martyr_gallery_delete",
            ),
        ]

        return custom_urls + urls

    # --------------------------------------------------
    # Permission helpers
    # --------------------------------------------------

    def check_media_permission(self, request, permission):
        permission_name = f"gallery.{permission}_gallerymedia"

        if not request.user.has_perm(permission_name):
            raise PermissionDenied

    def get_martyr(self, request, object_id):
        martyr = get_object_or_404(
            self.get_queryset(request),
            pk=object_id,
        )

        if not self.has_change_permission(request, martyr):
            raise PermissionDenied

        return martyr

    def get_gallery_media(self, martyr, media_id):
        return get_object_or_404(
            GalleryMedia.objects.select_related("gallery"),
            pk=media_id,
            gallery__martyr=martyr,
        )

    # --------------------------------------------------
    # Change form context
    # --------------------------------------------------

    def change_view(
        self,
        request,
        object_id,
        form_url="",
        extra_context=None,
    ):
        extra_context = extra_context or {}

        extra_context["gallery_upload_url"] = reverse(
            "admin:martyr_martyr_gallery_upload",
            args=[object_id],
        )

        return super().change_view(
            request,
            object_id,
            form_url,
            extra_context=extra_context,
        )

    # --------------------------------------------------
    # Gallery context
    # --------------------------------------------------

    def get_gallery_context(self, request, martyr, form):
        gallery, _ = Gallery.objects.get_or_create(
            martyr=martyr,
            defaults={
                "title": f"نگارخانه {martyr}",
            },
        )

        media_queryset = GalleryMedia.objects.filter(
            gallery=gallery
        ).order_by("order", "-created_at")

        images = media_queryset.filter(media_type="image")
        videos = media_queryset.filter(media_type="video")
        audios = media_queryset.filter(media_type="audio")

        return {
            **self.admin_site.each_context(request),

            "opts": self.model._meta,
            "original": martyr,
            "gallery": gallery,

            "title": f"مدیریت نگارخانه {martyr}",
            "form": form,

            "images": images,
            "videos": videos,
            "audios": audios,

            "image_count": images.count(),
            "video_count": videos.count(),
            "audio_count": audios.count(),

            "media_count": media_queryset.count(),

            "upload_url": reverse(
                "admin:martyr_martyr_gallery_upload",
                args=[martyr.pk],
            ),

            "has_add_media_permission": request.user.has_perm(
                "gallery.add_gallerymedia"
            ),

            "has_change_media_permission": request.user.has_perm(
                "gallery.change_gallerymedia"
            ),

            "has_delete_media_permission": request.user.has_perm(
                "gallery.delete_gallerymedia"
            ),
        }

    # --------------------------------------------------
    # Bulk delete media
    # --------------------------------------------------

    def bulk_delete_gallery_media(self, request, martyr, gallery):
        self.check_media_permission(request, "delete")

        media_ids = request.POST.getlist("media_ids")

        if not media_ids:
            self.message_user(
                request,
                "هیچ فایلی برای حذف انتخاب نشده است.",
                messages.WARNING,
            )
            return redirect(
                "admin:martyr_martyr_gallery_upload",
                object_id=martyr.pk,
            )

        queryset = GalleryMedia.objects.filter(
            gallery=gallery,
            pk__in=media_ids,
        )

        selected_count = queryset.count()

        if selected_count:
            queryset.delete()

            self.message_user(
                request,
                f"{selected_count} فایل با موفقیت حذف شد.",
                messages.SUCCESS,
            )
        else:
            self.message_user(
                request,
                "فایل انتخاب‌شده‌ای برای حذف پیدا نشد.",
                messages.WARNING,
            )

        return redirect(
            "admin:martyr_martyr_gallery_upload",
            object_id=martyr.pk,
        )

    # --------------------------------------------------
    # Upload media
    # --------------------------------------------------

    def upload_gallery_media(self, request, object_id):

        martyr = self.get_martyr(request, object_id)

        gallery, _ = Gallery.objects.get_or_create(
            martyr=martyr,
            defaults={
                "title": f"نگارخانه {martyr}",
            },
        )

        # حذف گروهی
        if (
            request.method == "POST"
            and request.POST.get("action") == "bulk_delete"
        ):
            return self.bulk_delete_gallery_media(
                request,
                martyr,
                gallery,
            )

        self.check_media_permission(request, "add")

        if request.method == "POST":

            form = GalleryBulkUploadForm(
                request.POST,
                request.FILES,
            )

            if form.is_valid():

                media_type = form.cleaned_data["media_type"]
                files = form.cleaned_data["files"]

                last_order = (
                    GalleryMedia.objects
                    .filter(gallery=gallery)
                    .aggregate(max_order=Max("order"))["max_order"]
                    or 0
                )

                media_objects = []

                try:
                    for index, uploaded_file in enumerate(
                        files,
                        start=1,
                    ):
                        media = GalleryMedia(
                            gallery=gallery,
                            media_type=media_type,
                            file=uploaded_file,
                            order=last_order + index,
                        )

                        media.prepare_images_for_save()
                        media_objects.append(media)

                    with transaction.atomic():
                        GalleryMedia.objects.bulk_create(
                            media_objects,
                            batch_size=100,
                        )

                except Exception:
                    for media in media_objects:
                        if media.file and media.file.name:
                            try:
                                media.file.storage.delete(
                                    media.file.name
                                )
                            except Exception:
                                pass

                    raise

                self.message_user(
                    request,
                    f"{len(media_objects)} فایل با موفقیت بارگذاری شد.",
                    messages.SUCCESS,
                )

                return redirect(
                    "admin:martyr_martyr_gallery_upload",
                    object_id=martyr.pk,
                )

        else:
            form = GalleryBulkUploadForm()

        context = self.get_gallery_context(
            request,
            martyr,
            form,
        )

        return render(
            request,
            "admin/martyr/gallery/upload.html",
            context,
        )

    # --------------------------------------------------
    # Edit media
    # --------------------------------------------------

    def edit_gallery_media(
        self,
        request,
        object_id,
        media_id,
    ):

        martyr = self.get_martyr(request, object_id)

        self.check_media_permission(request, "change")

        media = self.get_gallery_media(
            martyr,
            media_id,
        )

        if request.method == "POST":

            form = GalleryMediaAdminForm(
                request.POST,
                instance=media,
            )

            if form.is_valid():
                form.save()

                self.message_user(
                    request,
                    "اطلاعات رسانه با موفقیت ویرایش شد.",
                    messages.SUCCESS,
                )

                return redirect(
                    "admin:martyr_martyr_gallery_upload",
                    object_id=martyr.pk,
                )

        else:
            form = GalleryMediaAdminForm(
                instance=media,
            )

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "original": martyr,
            "media": media,
            "form": form,
            "title": "ویرایش رسانه نگارخانه",
            "back_url": reverse(
                "admin:martyr_martyr_gallery_upload",
                args=[martyr.pk],
            ),
        }

        return render(
            request,
            "admin/martyr/gallery/edit.html",
            context,
        )

    # --------------------------------------------------
    # Delete single media
    # --------------------------------------------------

    def delete_gallery_media(
        self,
        request,
        object_id,
        media_id,
    ):

        if request.method != "POST":
            raise PermissionDenied

        martyr = self.get_martyr(request, object_id)

        self.check_media_permission(request, "delete")

        media = self.get_gallery_media(
            martyr,
            media_id,
        )

        # حذف فایل فیزیکی توسط سیگنال سراسری انجام می‌شود.
        media.delete()

        self.message_user(
            request,
            "رسانه با موفقیت حذف شد.",
            messages.SUCCESS,
        )

        return redirect(
            "admin:martyr_martyr_gallery_upload",
            object_id=martyr.pk,
        )

    # --------------------------------------------------
    # Admin display methods
    # --------------------------------------------------

    @admin.display(
        description="نام و نام خانوادگی",
        ordering="first_name",
    )
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    @admin.display(description="تصویر شناسنامه")
    def id_image_preview(self, obj):
        if obj.identity_image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="max-height:80px;max-width:80px;" />'
                '</a>',
                obj.identity_image.url,
                obj.identity_image.url,
            )

        return "بدون تصویر"

    @admin.display(description="تصویر کاور")
    def cover_image_preview(self, obj):
        if obj.cover_image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="max-height:80px;max-width:80px;" />'
                '</a>',
                obj.cover_image.url,
                obj.cover_image.url,
            )

        return "بدون تصویر"
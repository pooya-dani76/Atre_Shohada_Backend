from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Max
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path, reverse

from .models import Gallery, GalleryMedia
from martyr.forms import GalleryBulkUploadForm, GalleryMediaAdminForm


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "martyr_display",
        "is_published",
        "created_at",
    )

    search_fields = (
        "title",
        "martyr__first_name",
        "martyr__last_name",
    )

    list_filter = ("is_published",)
    readonly_fields = ("created_at", "updated_at")

    change_list_template = "admin/gallery/gallery/change_list.html"

    # --------------------------------------------------
    # Custom URLs
    # --------------------------------------------------

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "main/",
                self.admin_site.admin_view(self.manage_main_gallery),
                name="gallery_main_manage",
            ),
            path(
                "main/media/<int:media_id>/edit/",
                self.admin_site.admin_view(self.edit_main_media),
                name="gallery_main_media_edit",
            ),
            path(
                "main/media/<int:media_id>/delete/",
                self.admin_site.admin_view(self.delete_main_media),
                name="gallery_main_media_delete",
            ),
        ]

        return custom_urls + urls

    # --------------------------------------------------
    # Permission helpers
    # --------------------------------------------------

    def check_media_permission(self, request, action):
        permission = f"gallery.{action}_gallerymedia"

        if not request.user.has_perm(permission):
            raise PermissionDenied

    def get_main_gallery(self):
        gallery, _ = Gallery.objects.get_or_create(
            martyr=None,
            defaults={
                "title": "نگارخانه اصلی سایت",
            },
        )
        return gallery

    def get_main_media(self, media_id):
        gallery = self.get_main_gallery()

        return get_object_or_404(
            GalleryMedia.objects.select_related("gallery"),
            pk=media_id,
            gallery=gallery,
        )

    # --------------------------------------------------
    # Main gallery context
    # --------------------------------------------------

    def get_main_gallery_context(self, request, form=None):
        gallery = self.get_main_gallery()

        media_queryset = GalleryMedia.objects.filter(
            gallery=gallery
        ).order_by("order", "-created_at")

        images = media_queryset.filter(media_type="image")
        videos = media_queryset.filter(media_type="video")
        audios = media_queryset.filter(media_type="audio")

        return {
            **self.admin_site.each_context(request),

            "opts": self.model._meta,
            "title": "مدیریت نگارخانه اصلی سایت",
            "gallery": gallery,
            "form": form or GalleryBulkUploadForm(),

            "images": images,
            "videos": videos,
            "audios": audios,

            "image_count": images.count(),
            "video_count": videos.count(),
            "audio_count": audios.count(),
            "media_count": media_queryset.count(),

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
    # Bulk delete main gallery media
    # --------------------------------------------------

    def bulk_delete_main_media(self, request, gallery):
        self.check_media_permission(request, "delete")

        media_ids = request.POST.getlist("media_ids")

        if not media_ids:
            self.message_user(
                request,
                "هیچ فایلی برای حذف انتخاب نشده است.",
                messages.WARNING,
            )
            return redirect("admin:gallery_main_manage")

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

        return redirect("admin:gallery_main_manage")

    # --------------------------------------------------
    # Manage and upload
    # --------------------------------------------------

    def manage_main_gallery(self, request):

        self.check_media_permission(request, "view")

        gallery = self.get_main_gallery()

        # حذف گروهی
        if (
            request.method == "POST"
            and request.POST.get("action") == "bulk_delete"
        ):
            return self.bulk_delete_main_media(
                request,
                gallery,
            )

        if request.method == "POST":

            self.check_media_permission(request, "add")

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

                return redirect("admin:gallery_main_manage")

        else:
            form = GalleryBulkUploadForm()

        context = self.get_main_gallery_context(
            request,
            form,
        )

        return render(
            request,
            "admin/gallery/main_gallery/manage.html",
            context,
        )

    # --------------------------------------------------
    # Edit media
    # --------------------------------------------------

    def edit_main_media(self, request, media_id):

        self.check_media_permission(request, "change")

        media = self.get_main_media(media_id)

        if request.method == "POST":

            form = GalleryMediaAdminForm(
                request.POST,
                instance=media,
            )

            if form.is_valid():
                form.save()

                self.message_user(
                    request,
                    "رسانه با موفقیت ویرایش شد.",
                    messages.SUCCESS,
                )

                return redirect("admin:gallery_main_manage")

        else:
            form = GalleryMediaAdminForm(instance=media)

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "ویرایش رسانه نگارخانه اصلی",
            "media": media,
            "form": form,
            "back_url": reverse("admin:gallery_main_manage"),
        }

        return render(
            request,
            "admin/gallery/main_gallery/edit.html",
            context,
        )

    # --------------------------------------------------
    # Delete single media
    # --------------------------------------------------

    def delete_main_media(self, request, media_id):

        if request.method != "POST":
            raise PermissionDenied

        self.check_media_permission(request, "delete")

        media = self.get_main_media(media_id)

        # حذف فایل فیزیکی توسط سیگنال سراسری انجام می‌شود.
        media.delete()

        self.message_user(
            request,
            "رسانه با موفقیت حذف شد.",
            messages.SUCCESS,
        )

        return redirect("admin:gallery_main_manage")

    # --------------------------------------------------
    # Admin display
    # --------------------------------------------------

    @admin.display(description="شهید")
    def martyr_display(self, obj):
        if obj.martyr:
            return str(obj.martyr)
        return "نگارخانه اصلی سایت"

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        extra_context["main_gallery_url"] = reverse(
            "admin:gallery_main_manage"
        )

        return super().changelist_view(
            request,
            extra_context=extra_context,
        )
from django.contrib import admin
from .models import ContactUs


@admin.register(ContactUs)
class ContactUsAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "seen"
    ]
    list_filter = ['seen']
    ordering = ['-created_at']
    readonly_fields = ("name", "email", "phone", "message", "seen", "created_at", "updated_at")

    class Media:
        # When the admin changelist is restored from the browser back-forward
        # cache, refresh it so the updated `seen` value is shown immediately.
        js = ("contact_us/admin/refresh_seen_status.js",)

    def has_add_permission(self, request):
        return False
    
    # def has_delete_permission(self, request, obj=None):
    #     return False
    
    def get_object(self, request, object_id, from_field=None):
        obj = super().get_object(request, object_id, from_field)
        if obj and not obj.seen:
            obj.seen = True
            obj.save(update_fields=["seen"])
        return obj

from rest_framework import serializers
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse, inline_serializer
from .serializers import GalleryMediaSerializer
from drf_spectacular.utils import inline_serializer



GalleryMediaPaginatedResponse = inline_serializer(
    name="GalleryMediaPaginatedResponse",
    fields={
        "message": serializers.CharField(
            help_text="پیام پاسخ"
        ),
        "count": serializers.IntegerField(
            help_text="تعداد کل رسانه‌ها"
        ),
        "next": serializers.URLField(
            allow_null=True,
            help_text="آدرس صفحه بعد"
        ),
        "previous": serializers.URLField(
            allow_null=True,
            help_text="آدرس صفحه قبل"
        ),
        "data": GalleryMediaSerializer(
            many=True,
            help_text="لیست رسانه‌ها"
        ),
    }
)



GALLERY_PAGINATION_PARAMETERS = [
    OpenApiParameter(
        name="page",
        type=int,
        location=OpenApiParameter.QUERY,
        required=False,
        description="شماره صفحه موردنظر",
        default=1,
    ),
    OpenApiParameter(
        name="page_size",
        type=int,
        location=OpenApiParameter.QUERY,
        required=False,
        description="تعداد رسانه در هر صفحه (حداکثر 100)",
        default=10,
    ),
]


# ==========================================
# Response Schemas
# ==========================================

GalleryMediaPaginatedResponse = inline_serializer(
    name="GalleryMediaPaginatedResponse",
    fields={
        "message": serializers.CharField(),
        "count": serializers.IntegerField(),
        "next": serializers.URLField(allow_null=True),
        "previous": serializers.URLField(allow_null=True),
        "data": GalleryMediaSerializer(many=True),
    }
)

GalleryNotFoundResponse = inline_serializer(
    name="GalleryNotFoundResponse",
    fields={
        "detail": serializers.CharField()
    }
)


# ==========================================
# Common Parameters
# ==========================================

GALLERY_PAGINATION_PARAMETERS = [
    OpenApiParameter(
        name="page",
        type=int,
        location=OpenApiParameter.QUERY,
        required=False,
        description="شماره صفحه",
    ),
    OpenApiParameter(
        name="page_size",
        type=int,
        location=OpenApiParameter.QUERY,
        required=False,
        description="تعداد نتایج در هر صفحه (حداکثر 100)",
    ),
]


# ==========================================
# Schema Decorator
# ==========================================

def gallery_schema(
    summary,
    description,
    operation_id,
    media_type,
    is_martyr=False,
):

    parameters = list(GALLERY_PAGINATION_PARAMETERS)

    responses = {
        200: GalleryMediaPaginatedResponse,
    }

    if is_martyr:

        parameters.append(
            OpenApiParameter(
                name="martyr_id",
                type=int,
                location=OpenApiParameter.PATH,
                required=True,
                description="شناسه شهید",
            )
        )

        responses[404] = OpenApiResponse(
            response=GalleryNotFoundResponse,
            description="شهید موردنظر یافت نشد یا فعال نیست."
        )

    return extend_schema(
        tags=["Gallery"],
        summary=summary,
        description=f"{description}\n\nنوع رسانه: `{media_type}`",
        operation_id=operation_id,
        parameters=parameters,
        responses=responses,
    )

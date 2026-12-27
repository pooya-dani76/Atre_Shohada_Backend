from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework import status
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from .serializers import (
    MartyrListSerializer,
    MartyrResponseSerializer,
    MartyrFiltersResponseSerializer,
    MartyrCategorySerializer,
    MartyrDispatchTypeSerializer,
    SalavatSubmitSerializer,
    SalavatResponseSerializer,
)
from .models import Martyr, MartyrCategory, MartyrDispatchType, MarriageStatus
from .paginations import MartyrPagination
from utils.response_schema import ErrorResponseSerializer, api_key_parameter
from django.db.models import Q, F, Value
from .schema import martyr_list_parameters
from utils.services import normalize_martyr_search
from django.db.models.functions import Concat




class MartyrView(APIView):
    @extend_schema(
        summary="Retrieve Martyr Data",
        description="This endpoint retrieves data related to Martyr",
        responses={
            200: MartyrResponseSerializer,
            404: ErrorResponseSerializer,
            403: ErrorResponseSerializer,
        },
        parameters=[api_key_parameter],
        tags=["Martyr"]
    )
    def get(self, request: Request, id: int):
        martyr = get_object_or_404(Martyr, id=id, is_published=True)
        response_serializer =  MartyrResponseSerializer({"message": "Martyr Data Retrieved Successfully", "data": martyr}, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_200_OK)
    
    
class SpecialMartyrsListView(APIView): 
    
    @extend_schema(
        summary="Retrieve List of Special Martyrs",
        description="This endpoint retrieves a list of all Special Martyrs",
        responses={
            403: ErrorResponseSerializer,
            200: MartyrPagination.get_paginated_response_serializer(serializer=MartyrListSerializer),
        },
        parameters=martyr_list_parameters + [api_key_parameter],
        tags=["Martyr"]
    )
    def get(self, request: Request):
        martyrs = Martyr.objects.filter(is_published=True, special_martyr=True)

        paginator = MartyrPagination()
        paginated_martyrs = paginator.paginate_queryset(martyrs, request)

        serializer = MartyrListSerializer(
            paginated_martyrs,
            many=True,
            context={'request': request},
        )
        return paginator.get_paginated_response(serializer.data)   
    
    
class MartyrListView(APIView):
    @extend_schema(
        summary="Retrieve List of Martyrs",
        description="This endpoint retrieves a list of all Martyrs",
        responses={
            403: ErrorResponseSerializer,
            200: MartyrPagination.get_paginated_response_serializer(serializer=MartyrListSerializer),
        },
        parameters=martyr_list_parameters + [api_key_parameter],
        tags=["Martyr"]
    )
    def get(self, request: Request):
        name = request.query_params.get('name')
        dispatch_type = (
            request.query_params.get('dispatch_type')
            or request.query_params.get('dispatch')
        )
        martyrdom = request.query_params.get('martyrdom')
        graduation = request.query_params.get('graduation')
        married = request.query_params.get('married')
        category = request.query_params.get('category')

        # Foreign-key filters use the integer IDs returned by /martyrs/filters/.
        try:
            category_id = int(category) if category not in (None, '') else None
            dispatch_type_id = int(dispatch_type) if dispatch_type not in (None, '') else None
            if category_id is not None and category_id < 1:
                raise ValueError
            if dispatch_type_id is not None and dispatch_type_id < 1:
                raise ValueError
        except (TypeError, ValueError):
            return Response(
                {
                    "message": "پارامترهای category و dispatch_type باید شناسه عددی معتبر باشند.",
                    "data": None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if married is not None:
            if married.lower() == 'true':
                married = True
            elif married.lower() == 'false':
                married = False
            else:
                married = None

        martyrs = Martyr.objects.filter(is_published=True, special_martyr=False)

        if name:
            name = normalize_martyr_search(name)
            martyrs = martyrs.annotate(
                full_name=Concat(F('first_name'), Value(' '), F('last_name'))
            )
            for word in name:
                print(word, flush=True)
                martyrs = martyrs.filter(full_name__icontains=word)

        if married is not None:
            if married:
                martyrs = martyrs.filter(marriage_status=MarriageStatus.MARRIED)
            else:
                martyrs = martyrs.filter(marriage_status=MarriageStatus.SINGLE)

        if dispatch_type_id is not None:
            martyrs = martyrs.filter(dispatch_type_id=dispatch_type_id)

        if martyrdom:
            martyrs = martyrs.filter(martyrdom_location__icontains=martyrdom)

        if graduation:
            martyrs = martyrs.filter(graduation=graduation)

        if category_id is not None:
            martyrs = martyrs.filter(category_id=category_id)

        paginator = MartyrPagination()
        paginated_martyrs = paginator.paginate_queryset(martyrs, request)

        serializer = MartyrListSerializer(
            paginated_martyrs,
            many=True,
            context={'request': request},
        )
        return paginator.get_paginated_response(serializer.data)


class MartyrFiltersView(APIView):
    @extend_schema(
        summary="دریافت دسته‌بندی‌ها و انواع اعزام شهدا",
        description="فهرست دسته‌بندی‌های شهدا و نوع اعزام‌های تعریف‌شده را برای ساخت فیلترهای فرانت‌اند برمی‌گرداند.",
        responses={200: MartyrFiltersResponseSerializer},
        parameters=[api_key_parameter],
        tags=["Martyr"],
    )
    def get(self, request: Request):
        categories = MartyrCategory.objects.filter(is_published=True)
        dispatch_types = MartyrDispatchType.objects.filter(is_published=True)

        return Response(
            {
                "message": "دسته‌بندی‌ها و انواع اعزام با موفقیت دریافت شدند.",
                "data": {
                    "categories": MartyrCategorySerializer(categories, many=True).data,
                    "dispatch_types": MartyrDispatchTypeSerializer(dispatch_types, many=True).data,
                },
            },
            status=status.HTTP_200_OK,
        )

    
    
class MartyrSalavatAPIView(APIView):
    
    @extend_schema(
        tags=["Martyr"],
        summary="ثبت تعداد صلوات‌های شهید",
        request=SalavatSubmitSerializer,
        responses={
            200: SalavatResponseSerializer,
            400: None,
            404: None,
        }
    )
    def post(self, request, martyr_id):
        serializer = SalavatSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        count = serializer.validated_data["count"]
        martyr = get_object_or_404(Martyr, pk=martyr_id)

        Martyr.objects.filter(pk=martyr.pk).update(salavat_count=F("salavat_count") + count)

        martyr.refresh_from_db(fields=["salavat_count"])

        return Response({
            "message": "صلوات‌ها با موفقیت ثبت شدند.",
            "submitted_count": count,
            "total_count": martyr.salavat_count,
        }, status=status.HTTP_200_OK)       
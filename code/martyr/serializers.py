from .models import Martyr, MartyrCategory, MartyrDispatchType
from utils.response_schema import BaseSafeImageSerializer, BaseResponseSerializer
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers



class MartyrSerializer(BaseSafeImageSerializer):
    '''Serializer for the Martyr model, excluding the 'is_published' field and making 'id', 'created_at', and 'updated_at' read-only'''
    
    class Meta:
        model = Martyr
        fields = ["first_name", "last_name", "birth_year", "cover_image", "identity_image", "martyrdom_location",
                  "testament", "biography", "narrative", "martyrdom_date", "salavat_count"]
        read_only_fields = ['id', 'created_at', 'updated_at']
        


class MartyrListSerializer(BaseSafeImageSerializer):
    '''Serializer for listing Martyr instances, including only 'id', 'first_name', 'last_name', and 'image' fields'''
    
    class Meta:
        model = Martyr
        fields = ['id', 'first_name', 'last_name', 'cover_image']  
        
        
class MartyrCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MartyrCategory
        fields = ["id", "name", "description"]


class MartyrDispatchTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MartyrDispatchType
        fields = ["id", "name", "description"]


class MartyrFiltersDataSerializer(serializers.Serializer):
    categories = MartyrCategorySerializer(many=True)
    dispatch_types = MartyrDispatchTypeSerializer(many=True)


class MartyrFiltersResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    data = MartyrFiltersDataSerializer()


class MartyrResponseSerializer(BaseResponseSerializer):
    data = MartyrSerializer() 
    

class SalavatSubmitSerializer(serializers.Serializer):
    count = serializers.IntegerField(
        min_value=1,
        max_value=10000,
        error_messages={
            "required": "تعداد صلوات الزامی است.",
            "invalid": "تعداد صلوات باید عدد صحیح باشد.",
            "min_value": "تعداد صلوات باید حداقل ۱ باشد.",
            "max_value": "تعداد صلوات نمی‌تواند بیشتر از ۱۰۰۰۰ باشد.",
        }
    )


class SalavatResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    total_count = serializers.IntegerField()
    submitted_count = serializers.IntegerField(required=False)
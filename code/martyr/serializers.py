from .models import Martyr
from utils.response_schema import BaseSafeImageSerializer, BaseResponseSerializer
from drf_spectacular.utils import extend_schema_field



class MartyrSerializer(BaseSafeImageSerializer):
    '''Serializer for the Martyr model, excluding the 'is_published' field and making 'id', 'created_at', and 'updated_at' read-only'''
    
    class Meta:
        model = Martyr
        fields = ["first_name", "last_name", "birth_year", "cover_image", "identity_image", "martyrdom_location",  "testament", "biography", "narrative", "martyrdom_date"]
        read_only_fields = ['id', 'created_at', 'updated_at']
        


class MartyrListSerializer(BaseSafeImageSerializer):
    '''Serializer for listing Martyr instances, including only 'id', 'first_name', 'last_name', and 'image' fields'''
    
    class Meta:
        model = Martyr
        fields = ['id', 'first_name', 'last_name', 'cover_image']  
        
        
class MartyrResponseSerializer(BaseResponseSerializer):
    data = MartyrSerializer()          
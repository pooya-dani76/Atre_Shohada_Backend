from utils.response_schema import BaseSafeImageSerializer
from .models import Gallery

class GallerySerializer(BaseSafeImageSerializer):
    '''Serializer for the Gallery model, excluding the 'is_published' field and making 'id', 'created_at', and 'updated_at' read-only'''
    class Meta:
        model = Gallery
        fields = ['martyr', 'description', 'image']
        
        

from rest_framework import serializers

from .models import GalleryMedia


class GalleryMediaSerializer(serializers.ModelSerializer):

    class Meta:
        model = GalleryMedia
        fields = [
            "id",
            "title",
            "description",
            "file",
        ]
        read_only_fields = fields
        
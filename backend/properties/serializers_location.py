from rest_framework import serializers
from .models_location import State, LGA


class LGASerializer(serializers.ModelSerializer):
    class Meta:
        model = LGA
        fields = ['id', 'name']


class StateSerializer(serializers.ModelSerializer):
    lgas = LGASerializer(many=True, read_only=True)
    lga_count = serializers.SerializerMethodField()

    class Meta:
        model = State
        fields = ['id', 'name', 'code', 'capital', 'geo_zone', 'lgas', 'lga_count']

    def get_lga_count(self, obj):
        return obj.lgas.count()


class StateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for state lists without LGAs"""
    class Meta:
        model = State
        fields = ['id', 'name', 'code', 'capital', 'geo_zone']

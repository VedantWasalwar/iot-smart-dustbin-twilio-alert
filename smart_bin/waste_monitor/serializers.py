from rest_framework import serializers

from .models import WasteData


class WasteDataCreateSerializer(serializers.Serializer):
    distance = serializers.FloatField()


class WasteDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = WasteData
        fields = ["distance", "status", "timestamp"]


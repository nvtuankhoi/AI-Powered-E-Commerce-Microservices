from rest_framework import serializers

from .models import Interaction, UserBehaviorSummary


class InteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interaction
        fields = '__all__'


class UserBehaviorSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBehaviorSummary
        fields = '__all__'


class InteractionCreateSerializer(serializers.ModelSerializer):
    metadata = serializers.JSONField(required=False, default=dict)

    class Meta:
        model = Interaction
        fields = ['user_id', 'product_id', 'session_id', 'action', 'query', 'metadata']
        extra_kwargs = {
            'product_id': {'required': False, 'allow_null': True},
            'query': {'required': False, 'allow_blank': True},
        }

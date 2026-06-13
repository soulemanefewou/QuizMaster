from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='related_quiz.title', read_only=True, allow_null=True)
    badge_name = serializers.CharField(source='related_badge.name', read_only=True, allow_null=True)

    class Meta:
        model = Notification
        fields = (
            'id', 'title', 'message', 'notification_type', 'is_read',
            'is_global', 'quiz_title', 'badge_name',
            'related_quiz_id', 'related_badge_id', 'created_at'
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # For global notifications, user field is null
        data['is_for_user'] = instance.user is not None
        return data


class AdminNotificationSerializer(serializers.ModelSerializer):
    """Serializer for creating global admin announcements"""
    class Meta:
        model = Notification
        fields = ('title', 'message', 'notification_type', 'is_global')

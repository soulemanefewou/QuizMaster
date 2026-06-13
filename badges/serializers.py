from rest_framework import serializers
from .models import Badge, UserBadge


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ('id', 'name', 'description', 'badge_type', 'difficulty', 'icon', 'threshold', 'is_active')


class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ('id', 'badge', 'unlocked_at')


class BadgeCatalogSerializer(serializers.ModelSerializer):
    """Serializer for the badge catalog - shows all badges with user unlock status"""
    is_unlocked = serializers.SerializerMethodField()
    unlocked_at = serializers.SerializerMethodField()

    class Meta:
        model = Badge
        fields = ('id', 'name', 'description', 'badge_type', 'difficulty', 'icon',
                  'threshold', 'is_active', 'is_unlocked', 'unlocked_at')

    def get_is_unlocked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return UserBadge.objects.filter(user=request.user, badge=obj).exists()
        return False

    def get_unlocked_at(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            ub = UserBadge.objects.filter(user=request.user, badge=obj).first()
            return ub.unlocked_at if ub else None
        return None

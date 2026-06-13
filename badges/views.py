from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Badge, UserBadge
from .serializers import BadgeSerializer, UserBadgeSerializer, BadgeCatalogSerializer


class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class BadgeCatalogView(generics.ListAPIView):
    serializer_class = BadgeCatalogSerializer

    def get_queryset(self):
        return Badge.objects.filter(is_active=True)


class MyBadgesView(generics.ListAPIView):
    serializer_class = UserBadgeSerializer

    def get_queryset(self):
        return UserBadge.objects.filter(user=self.request.user)


class AdminBadgeListView(generics.ListCreateAPIView):
    serializer_class = BadgeSerializer
    permission_classes = [IsAdminUser]
    queryset = Badge.objects.all()


class AdminBadgeDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BadgeSerializer
    permission_classes = [IsAdminUser]
    queryset = Badge.objects.all()


class AdminAwardBadgeView(APIView):
    """Manually award a badge to a user (admin only)"""
    permission_classes = [IsAdminUser]

    def post(self, request):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        user_id = request.data.get('user_id')
        badge_id = request.data.get('badge_id')

        try:
            user = User.objects.get(pk=user_id)
            badge = Badge.objects.get(pk=badge_id)
        except (User.DoesNotExist, Badge.DoesNotExist):
            return Response({'detail': 'Utilisateur ou badge non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        user_badge, created = UserBadge.objects.get_or_create(user=user, badge=badge)
        if not created:
            return Response({'detail': 'L\'utilisateur possède déjà ce badge.'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(UserBadgeSerializer(user_badge).data, status=status.HTTP_201_CREATED)

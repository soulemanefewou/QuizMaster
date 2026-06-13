from django.db.models import Q
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer, AdminNotificationSerializer


class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(
            Q(user=self.request.user) | Q(is_global=True)
        ).order_by('-created_at')


class UnreadCountView(APIView):
    def get(self, request):
        count = Notification.objects.filter(
            Q(user=request.user) | Q(is_global=True),
            is_read=False
        ).count()
        return Response({'unread_count': count})


class MarkAsReadView(APIView):
    def post(self, request, pk):
        try:
            notification = Notification.objects.get(
                Q(user=request.user) | Q(is_global=True),
                pk=pk
            )
            notification.is_read = True
            notification.save()
            return Response({'detail': 'Notification marquée comme lue.'})
        except Notification.DoesNotExist:
            return Response({'detail': 'Notification non trouvée.'}, status=status.HTTP_404_NOT_FOUND)


class MarkAllReadView(APIView):
    def post(self, request):
        Notification.objects.filter(
            Q(user=request.user) | Q(is_global=True),
            is_read=False
        ).update(is_read=True)
        return Response({'detail': 'Toutes les notifications ont été marquées comme lues.'})


# Admin views
class AdminSendGlobalNotificationView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = AdminNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        notification = Notification.objects.create(
            title=serializer.validated_data['title'],
            message=serializer.validated_data['message'],
            notification_type=serializer.validated_data.get('notification_type', 'admin_announcement'),
            is_global=True
        )

        return Response(NotificationSerializer(notification).data, status=status.HTTP_201_CREATED)

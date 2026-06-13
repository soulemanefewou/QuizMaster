from django.urls import path
from . import views

urlpatterns = [
    path('', views.NotificationListView.as_view(), name='notification_list'),
    path('unread-count/', views.UnreadCountView.as_view(), name='unread_count'),
    path('<int:pk>/read/', views.MarkAsReadView.as_view(), name='mark_read'),
    path('mark-all-read/', views.MarkAllReadView.as_view(), name='mark_all_read'),

    # Admin
    path('admin/send/', views.AdminSendGlobalNotificationView.as_view(), name='admin_send_notification'),
]

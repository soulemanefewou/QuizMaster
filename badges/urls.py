from django.urls import path
from . import views

urlpatterns = [
    path('catalog/', views.BadgeCatalogView.as_view(), name='badge_catalog'),
    path('my-badges/', views.MyBadgesView.as_view(), name='my_badges'),

    # Admin endpoints
    path('admin/', views.AdminBadgeListView.as_view(), name='admin_badge_list'),
    path('admin/<int:pk>/', views.AdminBadgeDetailView.as_view(), name='admin_badge_detail'),
    path('admin/award/', views.AdminAwardBadgeView.as_view(), name='admin_award_badge'),
]

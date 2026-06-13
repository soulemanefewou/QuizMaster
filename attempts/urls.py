from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.AttemptSubmitView.as_view(), name='attempt_submit'),
    path('history/', views.AttemptHistoryView.as_view(), name='attempt_history'),
    path('stats/', views.UserStatsView.as_view(), name='user_stats'),
    path('<int:pk>/', views.AttemptDetailView.as_view(), name='attempt_detail'),
]

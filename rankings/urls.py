from django.urls import path
from . import views

urlpatterns = [
    path('global/', views.GlobalRankingView.as_view(), name='global_ranking'),
    path('weekly/', views.WeeklyRankingView.as_view(), name='weekly_ranking'),
    path('monthly/', views.MonthlyRankingView.as_view(), name='monthly_ranking'),
    path('quiz/<int:quiz_id>/', views.QuizRankingView.as_view(), name='quiz_ranking'),
    path('me/', views.UserRankingView.as_view(), name='user_ranking'),
    path('refresh/', views.RefreshRankingsView.as_view(), name='refresh_rankings'),
]

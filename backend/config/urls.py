# config/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/quizzes/', include('quizzes.urls')),
    path('api/attempts/', include('attempts.urls')),
    path('api/rankings/', include('rankings.urls')),
    path('api/badges/', include('badges.urls')),
    path('api/notifications/', include('notifications.urls')),
]
from django.urls import path
from . import views

urlpatterns = [
    # Public endpoints
    path('', views.QuizListView.as_view(), name='quiz_list'),
    path('<int:pk>/', views.QuizDetailView.as_view(), name='quiz_detail'),
    path('<int:pk>/start/', views.QuizStartView.as_view(), name='quiz_start'),
    path('<int:pk>/correction/', views.QuizCorrectionView.as_view(), name='quiz_correction'),

    # Admin endpoints
    path('admin/', views.AdminQuizListView.as_view(), name='admin_quiz_list'),
    path('admin/import/', views.AdminQuizImportView.as_view(), name='admin_quiz_import'),
    path('admin/categories/', views.AdminQuizCategoriesView.as_view(), name='admin_quiz_categories'),
    path('admin/<int:pk>/', views.AdminQuizDetailView.as_view(), name='admin_quiz_detail'),
    path('admin/<int:pk>/publish/', views.AdminQuizPublishView.as_view(), name='admin_quiz_publish'),
    path('admin/<int:pk>/archive/', views.AdminQuizArchiveView.as_view(), name='admin_quiz_archive'),
]

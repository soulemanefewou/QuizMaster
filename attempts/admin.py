from django.contrib import admin
from .models import Attempt, AttemptAnswer


class AttemptAnswerInline(admin.TabularInline):
    model = AttemptAnswer
    extra = 0
    readonly_fields = ('question', 'selected_answer', 'is_correct')


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'max_score', 'percentage', 'time_spent', 'is_completed', 'is_cheating', 'started_at')
    list_filter = ('is_completed', 'is_cheating', 'quiz')
    search_fields = ('user__email', 'user__username', 'quiz__title')
    inlines = [AttemptAnswerInline]

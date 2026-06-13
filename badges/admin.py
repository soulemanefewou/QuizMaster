from django.contrib import admin
from .models import Badge, UserBadge


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('name', 'badge_type', 'difficulty', 'threshold', 'is_active', 'created_at')
    list_filter = ('badge_type', 'difficulty', 'is_active')
    search_fields = ('name', 'description')


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'badge', 'unlocked_at')
    list_filter = ('badge',)
    search_fields = ('user__email', 'user__username')

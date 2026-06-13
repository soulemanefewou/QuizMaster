from django.db import models
from django.conf import settings


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('new_quiz', 'Nouveau Quiz Publié'),
        ('ranking_lost', 'Perte de Place au Classement'),
        ('badge_unlocked', 'Badge Débloqué'),
        ('admin_announcement', 'Annonce Administrative'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='notifications', null=True, blank=True)
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    is_read = models.BooleanField(default=False)
    is_global = models.BooleanField(default=False,
                                    help_text='Si vrai, visible par tous les utilisateurs')
    related_quiz = models.ForeignKey('quizzes.Quiz', on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name='notifications')
    related_badge = models.ForeignKey('badges.Badge', on_delete=models.SET_NULL,
                                      null=True, blank=True, related_name='notifications')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"{self.title} ({self.notification_type})"

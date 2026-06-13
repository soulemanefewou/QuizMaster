from django.db import models
from django.conf import settings


class Badge(models.Model):
    BADGE_TYPES = (
        ('first_quiz', 'Premier Quiz'),
        ('correct_answers', 'Cumul de Bonnes Réponses'),
        ('perfect_score', 'Score Parfait'),
        ('streak', 'Série de Connexions'),
        ('quiz_count', 'Nombre de Quiz Complétés'),
        ('speed_demon', 'Démon de Vitesse'),
        ('custom', 'Personnalisé'),
    )

    DIFFICULTY_CHOICES = (
        ('bronze', 'Bronze'),
        ('silver', 'Argent'),
        ('gold', 'Or'),
        ('platinum', 'Platine'),
    )

    name = models.CharField(max_length=255)
    description = models.TextField()
    badge_type = models.CharField(max_length=30, choices=BADGE_TYPES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='bronze')
    icon = models.CharField(max_length=100, default='emoji_events',
                            help_text='Material icon name')
    threshold = models.IntegerField(default=1, help_text='Valeur seuil pour débloquer')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['difficulty', 'threshold']
        verbose_name = 'Badge'
        verbose_name_plural = 'Badges'

    def __str__(self):
        return f"{self.name} ({self.get_difficulty_display()})"


class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='user_badges')
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'badge')
        ordering = ['-unlocked_at']

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"

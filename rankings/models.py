from django.db import models
from django.conf import settings


class Ranking(models.Model):
    RANKING_TYPES = (
        ('global', 'Global'),
        ('weekly', 'Hebdomadaire'),
        ('monthly', 'Mensuel'),
        ('quiz', 'Par Quiz'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rankings')
    ranking_type = models.CharField(max_length=10, choices=RANKING_TYPES)
    quiz = models.ForeignKey('quizzes.Quiz', on_delete=models.CASCADE, null=True, blank=True,
                             related_name='rankings')
    rank = models.IntegerField(default=0)
    score = models.FloatField(default=0.0)
    total_quizzes = models.IntegerField(default=0)
    avg_percentage = models.FloatField(default=0.0)
    period_start = models.DateField(null=True, blank=True)
    period_end = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['rank']
        unique_together = ('user', 'ranking_type', 'quiz')

    def __str__(self):
        return f"#{self.rank} {self.user.username} ({self.ranking_type})"

from django.db import models
from django.conf import settings


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attempts')
    quiz = models.ForeignKey('quizzes.Quiz', on_delete=models.CASCADE, related_name='attempts')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent = models.IntegerField(default=0, help_text='Temps passé en secondes')
    score = models.IntegerField(default=0)
    max_score = models.IntegerField(default=0)
    percentage = models.FloatField(default=0.0)
    is_completed = models.BooleanField(default=False)
    is_cheating = models.BooleanField(default=False)
    cheating_details = models.TextField(blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Tentative'
        verbose_name_plural = 'Tentatives'

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} ({self.score}/{self.max_score})"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey('quizzes.Question', on_delete=models.CASCADE)
    selected_answer = models.ForeignKey('quizzes.Answer', on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('attempt', 'question')

    def __str__(self):
        return f"Q{self.question_id}: {'✓' if self.is_correct else '✗'}"

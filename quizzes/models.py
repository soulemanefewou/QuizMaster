from django.db import models
from django.conf import settings
import json


class Quiz(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Brouillon'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    difficulty = models.CharField(max_length=20, default='medium',
                                  choices=(('easy', 'Facile'), ('medium', 'Moyen'), ('hard', 'Difficile')))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    time_limit = models.IntegerField(default=300, help_text='Temps limite en secondes')
    max_attempts = models.IntegerField(default=0, help_text='0 = illimité')
    shuffle_questions = models.BooleanField(default=True)
    shuffle_answers = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='created_quizzes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    attempt_count = models.IntegerField(default=0)
    avg_score = models.FloatField(default=0.0)

    class Meta:
        verbose_name = 'Quiz'
        verbose_name_plural = 'Quiz'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def question_count(self):
        return self.questions.count()


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    explanation = models.TextField(blank=True, help_text='Explication pédagogique')
    order = models.IntegerField(default=0)
    image = models.ImageField(upload_to='questions/', blank=True, null=True)
    points = models.IntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}"


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{'✓' if self.is_correct else '✗'} {self.text[:50]}"


def import_quiz_from_json(json_data, created_by):
    """Import a quiz from JSON data.
    Expected format:
    {
        "title": "...",
        "description": "...",
        "category": "...",
        "difficulty": "easy|medium|hard",
        "time_limit": 300,
        "questions": [
            {
                "text": "...",
                "explanation": "...",
                "points": 1,
                "answers": [
                    {"text": "...", "is_correct": true},
                    {"text": "...", "is_correct": false}
                ]
            }
        ]
    }
    """
    if isinstance(json_data, str):
        data = json.loads(json_data)
    else:
        data = json_data

    quiz = Quiz.objects.create(
        title=data['title'],
        description=data.get('description', ''),
        category=data.get('category', ''),
        difficulty=data.get('difficulty', 'medium'),
        time_limit=data.get('time_limit', 300),
        created_by=created_by,
        status='draft'
    )

    for i, q_data in enumerate(data.get('questions', [])):
        question = Question.objects.create(
            quiz=quiz,
            text=q_data['text'],
            explanation=q_data.get('explanation', ''),
            order=i,
            points=q_data.get('points', 1)
        )
        for j, a_data in enumerate(q_data.get('answers', [])):
            Answer.objects.create(
                question=question,
                text=a_data['text'],
                is_correct=a_data.get('is_correct', False),
                order=j
            )

    return quiz

from django.utils import timezone
from django.db.models import Avg
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from quizzes.models import Quiz, Question, Answer
from .models import Attempt, AttemptAnswer
from .serializers import (
    SubmitAttemptSerializer, AttemptSerializer, AttemptListSerializer
)
from badges.utils import check_and_award_badges
from rankings.utils import update_rankings


class AttemptSubmitView(APIView):
    """Submit a completed quiz attempt - scoring is done server-side"""

    def post(self, request):
        serializer = SubmitAttemptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            quiz = Quiz.objects.get(pk=data['quiz_id'], status='published')
        except Quiz.DoesNotExist:
            return Response({'detail': 'Quiz non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        # Anti-cheat: validate time spent
        is_cheating = False
        cheating_details = []
        if data['time_spent'] > quiz.time_limit:
            is_cheating = True
            cheating_details.append(f"Temps dépassé: {data['time_spent']}s > {quiz.time_limit}s")

        # Create the attempt
        attempt = Attempt.objects.create(
            user=request.user,
            quiz=quiz,
            completed_at=timezone.now(),
            time_spent=min(data['time_spent'], quiz.time_limit),
            is_cheating=is_cheating,
            cheating_details='; '.join(cheating_details) if cheating_details else ''
        )

        # Server-side scoring
        score = 0
        max_score = 0
        questions_dict = {q.id: q for q in quiz.questions.all()}
        answers_dict = {}
        for q in quiz.questions.prefetch_related('answers').all():
            for a in q.answers.all():
                answers_dict[a.id] = a

        for answer_data in data['answers']:
            question_id = answer_data['question_id']
            answer_id = answer_data.get('answer_id')

            if question_id not in questions_dict:
                continue

            question = questions_dict[question_id]
            max_score += question.points

            is_correct = False
            selected_answer = None
            if answer_id and answer_id in answers_dict:
                selected_answer = answers_dict[answer_id]
                if selected_answer.question_id == question_id and selected_answer.is_correct:
                    is_correct = True
                    score += question.points

            AttemptAnswer.objects.create(
                attempt=attempt,
                question=question,
                selected_answer=selected_answer,
                is_correct=is_correct,
                answered_at=timezone.now()
            )

        if is_cheating:
            score = 0

        attempt.score = score
        attempt.max_score = max_score
        attempt.percentage = (score / max_score * 100) if max_score > 0 else 0
        attempt.is_completed = True
        attempt.save()

        # Update quiz stats
        quiz.attempt_count += 1
        all_attempts = Attempt.objects.filter(quiz=quiz, is_completed=True)
        quiz.avg_score = all_attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
        quiz.save()

        # Update user stats
        user = request.user
        user.total_quizzes_taken += 1
        user.total_correct_answers += sum(
            1 for a in attempt.answers.all() if a.is_correct
        )
        user.save()

        # Check and award badges
        check_and_award_badges(request.user)

        # Update rankings
        update_rankings()

        return Response(AttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class AttemptHistoryView(generics.ListAPIView):
    serializer_class = AttemptListSerializer

    def get_queryset(self):
        return Attempt.objects.filter(user=self.request.user, is_completed=True)


class AttemptDetailView(generics.RetrieveAPIView):
    serializer_class = AttemptSerializer

    def get_queryset(self):
        return Attempt.objects.filter(user=self.request.user)


class UserStatsView(APIView):
    """Get the current user's statistics"""

    def get(self, request):
        attempts = Attempt.objects.filter(user=request.user, is_completed=True)
        total_quizzes = attempts.count()
        avg_score = attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
        best_score = attempts.order_by('-percentage').first()
        total_time = sum(a.time_spent for a in attempts)

        # Quiz breakdown
        quiz_stats = []
        quizzes_attempted = attempts.values('quiz_id', 'quiz__title').distinct()
        for quiz_data in quizzes_attempted:
            quiz_attempts = attempts.filter(quiz_id=quiz_data['quiz_id'])
            quiz_stats.append({
                'quiz_id': quiz_data['quiz_id'],
                'quiz_title': quiz_data['quiz__title'],
                'attempts': quiz_attempts.count(),
                'best_score': quiz_attempts.order_by('-percentage').first().percentage if quiz_attempts.exists() else 0,
                'avg_score': quiz_attempts.aggregate(avg=Avg('percentage'))['avg'] or 0,
            })

        return Response({
            'total_quizzes': total_quizzes,
            'avg_score': round(avg_score, 2),
            'best_score': {
                'quiz': best_score.quiz.title,
                'score': best_score.percentage
            } if best_score else None,
            'total_time': total_time,
            'streak_days': request.user.streak_days,
            'total_correct_answers': request.user.total_correct_answers,
            'quiz_stats': quiz_stats
        })

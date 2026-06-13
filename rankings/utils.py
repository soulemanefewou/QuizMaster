from django.db.models import Avg, Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
import datetime


def update_rankings():
    """Update all ranking types: global, weekly, monthly, and per-quiz"""
    from attempts.models import Attempt
    from django.contrib.auth import get_user_model
    from .models import Ranking

    User = get_user_model()

    # Global rankings
    _update_global_rankings(User, Attempt, Ranking)

    # Weekly rankings
    _update_periodic_rankings(User, Attempt, Ranking, 'weekly')

    # Monthly rankings
    _update_periodic_rankings(User, Attempt, Ranking, 'monthly')

    # Per-quiz rankings
    _update_quiz_rankings(Attempt, Ranking)


def _update_global_rankings(User, Attempt, Ranking):
    """Calculate global rankings based on average percentage"""
    Ranking.objects.filter(ranking_type='global').delete()

    user_stats = Attempt.objects.filter(
        is_completed=True, is_cheating=False
    ).values('user', 'user__username').annotate(
        avg_pct=Avg('percentage'),
        total=Count('id')
    ).order_by('-avg_pct')

    for rank_num, stat in enumerate(user_stats, 1):
        Ranking.objects.create(
            user_id=stat['user'],
            ranking_type='global',
            rank=rank_num,
            score=stat['avg_pct'],
            total_quizzes=stat['total'],
            avg_percentage=stat['avg_pct']
        )


def _update_periodic_rankings(User, Attempt, Ranking, period_type):
    """Calculate weekly or monthly rankings"""
    Ranking.objects.filter(ranking_type=period_type).delete()

    now = timezone.now()
    if period_type == 'weekly':
        start_date = now - timedelta(days=7)
    else:  # monthly
        start_date = now - timedelta(days=30)

    user_stats = Attempt.objects.filter(
        is_completed=True, is_cheating=False,
        completed_at__gte=start_date
    ).values('user', 'user__username').annotate(
        avg_pct=Avg('percentage'),
        total=Count('id')
    ).order_by('-avg_pct')

    for rank_num, stat in enumerate(user_stats, 1):
        Ranking.objects.create(
            user_id=stat['user'],
            ranking_type=period_type,
            rank=rank_num,
            score=stat['avg_pct'],
            total_quizzes=stat['total'],
            avg_percentage=stat['avg_pct'],
            period_start=start_date.date(),
            period_end=now.date()
        )


def _update_quiz_rankings(Attempt, Ranking):
    """Calculate per-quiz rankings (best score, then fastest time)"""
    from quizzes.models import Quiz

    Ranking.objects.filter(ranking_type='quiz').delete()

    for quiz in Quiz.objects.filter(status='published'):
        user_best = Attempt.objects.filter(
            quiz=quiz, is_completed=True, is_cheating=False
        ).values('user').annotate(
            best_pct=Avg('percentage'),
            best_time=Sum('time_spent')
        ).order_by('-best_pct', 'best_time')

        for rank_num, stat in enumerate(user_best, 1):
            Ranking.objects.create(
                user_id=stat['user'],
                ranking_type='quiz',
                quiz=quiz,
                rank=rank_num,
                score=stat['best_pct'],
                total_quizzes=1,
                avg_percentage=stat['best_pct']
            )

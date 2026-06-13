from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Ranking
from .serializers import RankingSerializer
from .utils import update_rankings


class GlobalRankingView(generics.ListAPIView):
    serializer_class = RankingSerializer

    def get_queryset(self):
        return Ranking.objects.filter(ranking_type='global').select_related('user')[:100]


class WeeklyRankingView(generics.ListAPIView):
    serializer_class = RankingSerializer

    def get_queryset(self):
        return Ranking.objects.filter(ranking_type='weekly').select_related('user')[:100]


class MonthlyRankingView(generics.ListAPIView):
    serializer_class = RankingSerializer

    def get_queryset(self):
        return Ranking.objects.filter(ranking_type='monthly').select_related('user')[:100]


class QuizRankingView(generics.ListAPIView):
    serializer_class = RankingSerializer

    def get_queryset(self):
        quiz_id = self.kwargs.get('quiz_id')
        return Ranking.objects.filter(
            ranking_type='quiz', quiz_id=quiz_id
        ).select_related('user')[:100]


class RefreshRankingsView(APIView):
    """Manually trigger ranking recalculation"""

    def post(self, request):
        update_rankings()
        return Response({'detail': 'Classements mis à jour.'})


class UserRankingView(APIView):
    """Get the current user's rankings across all types"""

    def get(self, request):
        rankings = Ranking.objects.filter(user=request.user).select_related('quiz')
        data = {}
        for r in rankings:
            key = f"{r.ranking_type}_{r.quiz_id}" if r.quiz_id else r.ranking_type
            data[key] = RankingSerializer(r).data
        return Response(data)

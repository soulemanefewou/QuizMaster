from rest_framework import serializers
from .models import Ranking


class RankingSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    quiz_title = serializers.CharField(source='quiz.title', read_only=True, allow_null=True)

    class Meta:
        model = Ranking
        fields = (
            'id', 'user_id', 'username', 'ranking_type', 'quiz_id', 'quiz_title',
            'rank', 'score', 'total_quizzes', 'avg_percentage',
            'period_start', 'period_end'
        )

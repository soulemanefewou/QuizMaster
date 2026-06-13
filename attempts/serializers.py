from rest_framework import serializers
from .models import Attempt, AttemptAnswer


class SubmitAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    answer_id = serializers.IntegerField(allow_null=True)


class SubmitAttemptSerializer(serializers.Serializer):
    quiz_id = serializers.IntegerField()
    started_at = serializers.DateTimeField()
    time_spent = serializers.IntegerField()
    answers = SubmitAnswerSerializer(many=True)


class AttemptAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.text', read_only=True)
    selected_answer_text = serializers.CharField(source='selected_answer.text', read_only=True, allow_null=True)
    correct_answer_text = serializers.SerializerMethodField()

    class Meta:
        model = AttemptAnswer
        fields = ('id', 'question_id', 'question_text', 'selected_answer_id',
                  'selected_answer_text', 'is_correct', 'correct_answer_text', 'answered_at')

    def get_correct_answer_text(self, obj):
        correct = obj.question.answers.filter(is_correct=True).first()
        return correct.text if correct else None


class AttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    answers = AttemptAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Attempt
        fields = (
            'id', 'quiz_id', 'quiz_title', 'started_at', 'completed_at',
            'time_spent', 'score', 'max_score', 'percentage',
            'is_completed', 'is_cheating', 'answers'
        )


class AttemptListSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)

    class Meta:
        model = Attempt
        fields = (
            'id', 'quiz_id', 'quiz_title', 'started_at', 'completed_at',
            'time_spent', 'score', 'max_score', 'percentage',
            'is_completed'
        )

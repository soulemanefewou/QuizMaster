from rest_framework import serializers
from .models import Quiz, Question, Answer


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ('id', 'text', 'order')  # is_correct NOT exposed to client during quiz


class AnswerWithCorrectSerializer(serializers.ModelSerializer):
    """Used in result/correction view"""
    class Meta:
        model = Answer
        fields = ('id', 'text', 'is_correct', 'order')


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'text', 'order', 'image', 'points', 'answers')


class QuestionWithExplanationSerializer(serializers.ModelSerializer):
    answers = AnswerWithCorrectSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'text', 'order', 'image', 'points', 'explanation', 'answers')


class QuizListSerializer(serializers.ModelSerializer):
    question_count = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = Quiz
        fields = (
            'id', 'title', 'description', 'category', 'difficulty',
            'status', 'time_limit', 'question_count', 'created_by_name',
            'created_at', 'attempt_count', 'avg_score'
        )


class QuizDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    question_count = serializers.ReadOnlyField()
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = Quiz
        fields = (
            'id', 'title', 'description', 'category', 'difficulty',
            'status', 'time_limit', 'max_attempts', 'shuffle_questions',
            'shuffle_answers', 'question_count', 'created_by_name',
            'created_at', 'updated_at', 'attempt_count', 'avg_score',
            'questions'
        )


class QuizCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = (
            'id', 'title', 'description', 'category', 'difficulty',
            'status', 'time_limit', 'max_attempts', 'shuffle_questions',
            'shuffle_answers'
        )


class QuizImportSerializer(serializers.Serializer):
    file = serializers.FileField(required=False)
    json_data = serializers.JSONField(required=False)

    def validate(self, attrs):
        if not attrs.get('file') and not attrs.get('json_data'):
            raise serializers.ValidationError("Un fichier JSON ou des données JSON sont requis.")
        return attrs


# Admin serializers for question/answer CRUD
class AnswerCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ('id', 'text', 'is_correct', 'order')


class QuestionCreateSerializer(serializers.ModelSerializer):
    answers = AnswerCreateSerializer(many=True)

    class Meta:
        model = Question
        fields = ('id', 'text', 'explanation', 'order', 'points', 'answers')

    def create(self, validated_data):
        answers_data = validated_data.pop('answers')
        question = Question.objects.create(**validated_data)
        for answer_data in answers_data:
            Answer.objects.create(question=question, **answer_data)
        return question

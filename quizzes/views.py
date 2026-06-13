import json
import random
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Quiz, Question, Answer, import_quiz_from_json
from .serializers import (
    QuizListSerializer, QuizDetailSerializer, QuizCreateSerializer,
    QuizImportSerializer, QuestionSerializer, QuestionCreateSerializer,
    QuestionWithExplanationSerializer
)


class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class QuizListView(generics.ListAPIView):
    serializer_class = QuizListSerializer

    def get_queryset(self):
        queryset = Quiz.objects.filter(status='published')
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset


class QuizDetailView(generics.RetrieveAPIView):
    serializer_class = QuizDetailSerializer

    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_admin:
            return Quiz.objects.all()
        return Quiz.objects.filter(status='published')

    def retrieve(self, request, *args, **kwargs):
        quiz = self.get_object()
        serializer = self.get_serializer(quiz)
        data = serializer.data

        # Shuffle questions and answers if configured
        questions = list(data.get('questions', []))
        if quiz.shuffle_questions:
            random.shuffle(questions)
        for q in questions:
            if quiz.shuffle_answers:
                random.shuffle(q['answers'])
        data['questions'] = questions
        return Response(data)


class QuizStartView(APIView):
    """Start a quiz attempt - returns questions without correct answers"""

    def post(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk, status='published')
        except Quiz.DoesNotExist:
            return Response({'detail': 'Quiz non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        # Check max attempts
        if quiz.max_attempts > 0:
            from attempts.models import Attempt
            user_attempts = Attempt.objects.filter(user=request.user, quiz=quiz).count()
            if user_attempts >= quiz.max_attempts:
                return Response(
                    {'detail': 'Vous avez atteint le nombre maximum de tentatives pour ce quiz.'},
                    status=status.HTTP_403_FORBIDDEN
                )

        questions = list(quiz.questions.prefetch_related('answers').all())
        if quiz.shuffle_questions:
            random.shuffle(questions)

        questions_data = []
        for q in questions:
            answers = list(q.answers.all())
            if quiz.shuffle_answers:
                random.shuffle(answers)
            questions_data.append({
                'id': q.id,
                'text': q.text,
                'image': q.image.url if q.image else None,
                'points': q.points,
                'answers': [{'id': a.id, 'text': a.text, 'order': a.order} for a in answers]
            })

        return Response({
            'quiz_id': quiz.id,
            'title': quiz.title,
            'time_limit': quiz.time_limit,
            'question_count': len(questions_data),
            'questions': questions_data,
            'started_at': timezone.now().isoformat()
        })


class QuizCorrectionView(APIView):
    """View the correction after completing a quiz"""

    def get(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'detail': 'Quiz non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        questions = quiz.questions.prefetch_related('answers').all()
        serializer = QuestionWithExplanationSerializer(questions, many=True)
        return Response({
            'quiz_id': quiz.id,
            'title': quiz.title,
            'questions': serializer.data
        })


# Admin views
class AdminQuizListView(generics.ListCreateAPIView):
    serializer_class = QuizListSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Quiz.objects.all()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        return queryset

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return QuizCreateSerializer
        return QuizListSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AdminQuizDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = QuizDetailSerializer
    permission_classes = [IsAdminUser]
    queryset = Quiz.objects.all()

    def perform_update(self, serializer):
        instance = serializer.save()
        if instance.status == 'published' and not instance.published_at:
            instance.published_at = timezone.now()
            instance.save()
            # Create notification for new quiz
            from notifications.models import Notification
            Notification.objects.create(
                title='Nouveau quiz publié !',
                message=f'Le quiz "{instance.title}" vient d\'être publié. Venez tester vos connaissances !',
                notification_type='new_quiz',
                related_quiz=instance
            )


class AdminQuizImportView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = QuizImportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if serializer.validated_data.get('file'):
            file = serializer.validated_data['file']
            data = json.loads(file.read().decode('utf-8'))
        else:
            data = serializer.validated_data['json_data']

        quiz = import_quiz_from_json(data, request.user)
        return Response(QuizDetailSerializer(quiz).data, status=status.HTTP_201_CREATED)


class AdminQuizPublishView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'detail': 'Quiz non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        quiz.status = 'published'
        quiz.published_at = timezone.now()
        quiz.save()
        return Response({'detail': f'Quiz "{quiz.title}" publié avec succès.'})


class AdminQuizArchiveView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({'detail': 'Quiz non trouvé.'}, status=status.HTTP_404_NOT_FOUND)

        quiz.status = 'archived'
        quiz.save()
        return Response({'detail': f'Quiz "{quiz.title}" archivé.'})


class AdminQuizCategoriesView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        categories = Quiz.objects.values_list('category', flat=True).distinct().order_by('category')
        return Response([c for c in categories if c])

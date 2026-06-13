from .models import Badge, UserBadge


def check_and_award_badges(user):
    """Check all badge conditions and award newly earned badges"""
    from attempts.models import Attempt

    newly_unlocked = []
    active_badges = Badge.objects.filter(is_active=True)
    existing_badge_ids = set(
        UserBadge.objects.filter(user=user).values_list('badge_id', flat=True)
    )

    for badge in active_badges:
        if badge.id in existing_badge_ids:
            continue

        earned = False

        if badge.badge_type == 'first_quiz':
            earned = Attempt.objects.filter(user=user, is_completed=True).count() >= 1

        elif badge.badge_type == 'quiz_count':
            earned = Attempt.objects.filter(user=user, is_completed=True).count() >= badge.threshold

        elif badge.badge_type == 'correct_answers':
            earned = user.total_correct_answers >= badge.threshold

        elif badge.badge_type == 'perfect_score':
            earned = Attempt.objects.filter(
                user=user, is_completed=True, percentage=100
            ).exists()

        elif badge.badge_type == 'streak':
            earned = user.streak_days >= badge.threshold

        elif badge.badge_type == 'speed_demon':
            # Complete a quiz in less than 30% of the time limit
            earned = Attempt.objects.filter(
                user=user, is_completed=True,
                time_spent__lt=30  # Less than 30 seconds
            ).exists()

        elif badge.badge_type == 'custom':
            # Custom badges are awarded manually by admins
            continue

        if earned:
            user_badge = UserBadge.objects.create(user=user, badge=badge)
            newly_unlocked.append(user_badge)

            # Create notification for badge unlock
            from notifications.models import Notification
            Notification.objects.create(
                user=user,
                title='Badge débloqué !',
                message=f'Félicitations ! Vous avez débloqué le badge "{badge.name}".',
                notification_type='badge_unlocked',
                related_badge=badge
            )

    return newly_unlocked


def create_default_badges():
    """Create the default set of badges"""
    defaults = [
        {'name': 'Premier Pas', 'description': 'Complétez votre premier quiz', 'badge_type': 'first_quiz', 'difficulty': 'bronze', 'threshold': 1, 'icon': 'flag'},
        {'name': 'Explorateur', 'description': 'Complétez 5 quiz', 'badge_type': 'quiz_count', 'difficulty': 'bronze', 'threshold': 5, 'icon': 'explore'},
        {'name': 'Aventurier', 'description': 'Complétez 10 quiz', 'badge_type': 'quiz_count', 'difficulty': 'silver', 'threshold': 10, 'icon': 'hiking'},
        {'name': 'Vétéran', 'description': 'Complétez 25 quiz', 'badge_type': 'quiz_count', 'difficulty': 'gold', 'threshold': 25, 'icon': 'military_tech'},
        {'name': 'Légende', 'description': 'Complétez 50 quiz', 'badge_type': 'quiz_count', 'difficulty': 'platinum', 'threshold': 50, 'icon': 'workspace_premium'},
        {'name': 'Bon Répondeur', 'description': 'Cumulez 25 bonnes réponses', 'badge_type': 'correct_answers', 'difficulty': 'bronze', 'threshold': 25, 'icon': 'thumb_up'},
        {'name': 'Expert', 'description': 'Cumulez 100 bonnes réponses', 'badge_type': 'correct_answers', 'difficulty': 'silver', 'threshold': 100, 'icon': 'stars'},
        {'name': 'Maître du Savoir', 'description': 'Cumulez 250 bonnes réponses', 'badge_type': 'correct_answers', 'difficulty': 'gold', 'threshold': 250, 'icon': 'school'},
        {'name': 'Perfectionniste', 'description': 'Obtenez un score parfait de 100%', 'badge_type': 'perfect_score', 'difficulty': 'gold', 'threshold': 1, 'icon': 'verified'},
        {'name': 'Habitué', 'description': 'Connectez-vous 3 jours consécutifs', 'badge_type': 'streak', 'difficulty': 'bronze', 'threshold': 3, 'icon': 'local_fire_department'},
        {'name': 'Assidu', 'description': 'Connectez-vous 7 jours consécutifs', 'badge_type': 'streak', 'difficulty': 'silver', 'threshold': 7, 'icon': 'whatshot'},
        {'name': 'Inarrêtable', 'description': 'Connectez-vous 30 jours consécutifs', 'badge_type': 'streak', 'difficulty': 'gold', 'threshold': 30, 'icon': 'bolt'},
        {'name': 'Éclair', 'description': 'Terminez un quiz en moins de 30 secondes', 'badge_type': 'speed_demon', 'difficulty': 'silver', 'threshold': 1, 'icon': 'flash_on'},
    ]

    for badge_data in defaults:
        Badge.objects.get_or_create(
            name=badge_data['name'],
            defaults=badge_data
        )

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Create or update the default admin user'

    def handle(self, *args, **options):
        email = 'admin@gmail.com'
        password = 'admin1234'
        username = 'admin'

        try:
            user = User.objects.get(email=email)
            # Update password if user exists
            user.set_password(password)
            user.role = 'super_admin'
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.save()
            self.stdout.write(self.style.SUCCESS(
                f'Admin user "{email}" updated successfully.'
            ))
        except User.DoesNotExist:
            user = User.objects.create_superuser(
                email=email,
                password=password,
                username=username,
                first_name='Admin',
                last_name='QuizMaster',
            )
            self.stdout.write(self.style.SUCCESS(
                f'Admin user "{email}" created successfully.'
            ))

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Set a user's password by email"

    def add_arguments(self, parser):
        parser.add_argument('--email', required=True, help='Email of the user')
        parser.add_argument('--password', required=True, help='New password to set')

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']

        User = get_user_model()
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise CommandError(f'User with email {email} does not exist.')

        user.set_password(password)
        user.save(update_fields=['password'])
        self.stdout.write(self.style.SUCCESS(f'Password updated for {email}'))


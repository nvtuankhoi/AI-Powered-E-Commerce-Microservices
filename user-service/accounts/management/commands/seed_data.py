from django.core.management.base import BaseCommand

from accounts.models import User


class Command(BaseCommand):
    help = 'Seed default admin, staff, and customer users.'

    def handle(self, *args, **options):
        created_count = 0

        users_to_seed = [
            {
                'username': 'admin',
                'password': 'admin123',
                'email': 'admin@ecom.vn',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'username': 'staff1',
                'password': 'staff123',
                'email': 'staff1@ecom.vn',
                'role': 'staff',
                'is_staff': True,
                'is_superuser': False,
            },
            {
                'username': 'staff2',
                'password': 'staff123',
                'email': 'staff2@ecom.vn',
                'role': 'staff',
                'is_staff': True,
                'is_superuser': False,
            },
        ]

        for index in range(1, 11):
            users_to_seed.append(
                {
                    'username': f'customer{index:02d}',
                    'password': 'customer123',
                    'email': f'customer{index:02d}@ecom.vn',
                    'role': 'customer',
                    'is_staff': False,
                    'is_superuser': False,
                }
            )

        for user_data in users_to_seed:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'role': user_data['role'],
                    'is_staff': user_data['is_staff'],
                    'is_superuser': user_data['is_superuser'],
                },
            )

            user.email = user_data['email']
            user.role = user_data['role']
            user.is_staff = user_data['is_staff']
            user.is_superuser = user_data['is_superuser']
            user.is_active = True
            user.set_password(user_data['password'])
            user.save()

            created_count += int(created)
            action = 'Created' if created else 'Updated'
            self.stdout.write(self.style.SUCCESS(f"{action} user: {user.username}"))

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed completed successfully. Newly created users: {created_count}. Total seeded users: {len(users_to_seed)}.'
            )
        )

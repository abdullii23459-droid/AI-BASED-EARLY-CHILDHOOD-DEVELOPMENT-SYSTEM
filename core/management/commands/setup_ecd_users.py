from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import UserProfile


class Command(BaseCommand):
    help = 'Create 5 sample users for ECD Dashboard with different governance levels'

    def handle(self, *args, **options):
        # Define the 5 users based on governance levels - Andhra Pradesh focus
        users_data = [
            {
                'username': 'aww_worker',
                'email': 'aww@ecd-screening.ap.in',
                'password': 'AWW@ECD2024',
                'first_name': 'Lakshmi',
                'last_name': 'Devi',
                'governance_level': 'aww',
                'anganwadi_centre': 'Tirupati AWC - Venkateswara Nagar',
            },
            {
                'username': 'sector_supervisor',
                'email': 'supervisor@ecd-screening.ap.in',
                'password': 'Supervisor@ECD2024',
                'first_name': 'Sanjay',
                'last_name': 'Kumar',
                'governance_level': 'sector',
                'sector_name': 'Tirupati Sector 3',
            },
            {
                'username': 'mandal_cdpo',
                'email': 'cdpo@ecd-screening.ap.in',
                'password': 'CDPO@ECD2024',
                'first_name': 'Dr. Padmavati',
                'last_name': 'Rao',
                'governance_level': 'mandal',
                'mandal_name': 'Tirupati Mandal',
            },
            {
                'username': 'district_officer',
                'email': 'officer@ecd-screening.ap.in',
                'password': 'Officer@ECD2024',
                'first_name': 'Dr. Suresh',
                'last_name': 'Reddy',
                'governance_level': 'district',
                'district_name': 'Tirupati District',
            },
            {
                'username': 'state_admin',
                'email': 'admin@ecd-screening.ap.in',
                'password': 'Admin@ECD2024',
                'first_name': 'Dr. Vijayalakshmi',
                'last_name': 'Naidu',
                'governance_level': 'state',
                'state_name': 'Andhra Pradesh',
            },
        ]

        created_users = []
        existing_users = []

        for user_data in users_data:
            try:
                user, created = User.objects.get_or_create(
                    username=user_data['username'],
                    defaults={
                        'email': user_data['email'],
                        'first_name': user_data['first_name'],
                        'last_name': user_data['last_name'],
                    }
                )

                if created:
                    user.set_password(user_data['password'])
                    user.save()
                    created_users.append(user)
                    self.stdout.write(
                        self.style.SUCCESS(f"✓ Created user: {user.username}")
                    )
                else:
                    existing_users.append(user)
                    self.stdout.write(
                        self.style.WARNING(f"⚠ User already exists: {user.username}")
                    )

                # Update or create user profile
                profile, profile_created = UserProfile.objects.get_or_create(user=user)
                profile.governance_level = user_data['governance_level']
                profile.anganwadi_centre = user_data.get('anganwadi_centre', '')
                profile.sector_name = user_data.get('sector_name', '')
                profile.mandal_name = user_data.get('mandal_name', '')
                profile.district_name = user_data.get('district_name', '')
                profile.state_name = user_data.get('state_name', '')
                profile.save()

                self.stdout.write(
                    self.style.SUCCESS(f"  └─ Profile set: {user_data['governance_level']}")
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"✗ Error creating user {user_data['username']}: {str(e)}")
                )

        # Print summary
        self.stdout.write("\n" + "="*60)
        self.stdout.write(self.style.SUCCESS("ECD Dashboard Users Setup Complete!"))
        self.stdout.write("="*60 + "\n")
        
        self.stdout.write(self.style.SUCCESS(f"Users Created: {len(created_users)}"))
        self.stdout.write(self.style.WARNING(f"Users Already Exist: {len(existing_users)}\n"))

        self.stdout.write(self.style.SUCCESS("Login Credentials:"))
        self.stdout.write("-" * 60)
        
        for user_data in users_data:
            self.stdout.write(
                f"\n👤 {user_data['first_name']} {user_data['last_name']} "
                f"({user_data['governance_level'].upper()})"
            )
            self.stdout.write(f"   Username: {user_data['username']}")
            self.stdout.write(f"   Password: {user_data['password']}")
            self.stdout.write(f"   Email: {user_data['email']}")

        self.stdout.write("\n" + "="*60)
        self.stdout.write(self.style.SUCCESS("Dashboard Access Levels:"))
        self.stdout.write("-" * 60)
        self.stdout.write("1. AWW (Anganwadi Worker) → View AWC-level data only")
        self.stdout.write("2. Sector Supervisor → View Sector aggregated data")
        self.stdout.write("3. Mandal CDPO → View Mandal-level data")
        self.stdout.write("4. District Officer → View District-level data")
        self.stdout.write("5. State Admin → View State-level strategic data")
        self.stdout.write("="*60)

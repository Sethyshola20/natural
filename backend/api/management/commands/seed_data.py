import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from api.models import Pitch, MaintenanceEntry
from django.utils import timezone

class Command(BaseCommand):
    help = 'Seeds the database with fake Pitch and Maintenance data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # Create a superuser if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Superuser created (admin/admin123)'))

        # Create some test users
        names = ['Seth', 'Jean', 'Marc', 'Luc']
        users = []
        for name in names:
            user, created = User.objects.get_or_create(username=name.lower())
            if created:
                user.set_password('password123')
                user.save()
            users.append(user)

        # Create Pitches
        pitch_names = ['Stade de France', 'Parc des Princes', 'Vélodrome', 'Geoffroy-Guichard']
        pitches = []
        for name in pitch_names:
            pitch, created = Pitch.objects.update_or_create(
                name=name,
                defaults={
                    'location': 'France',
                    'moisture': random.uniform(30, 90),
                    'nutrients': random.uniform(40, 85),
                    'soil_density': random.uniform(50, 95)
                }
            )
            pitch.calculate_ghi()
            pitches.append(pitch)

        # Create Maintenance Logs
        categories = ['LABOR', 'WATER', 'FERTILIZER', 'REPAIR']
        for pitch in pitches:
            for _ in range(5):
                cat = random.choice(categories)
                MaintenanceEntry.objects.create(
                    pitch=pitch,
                    performed_by=random.choice(users),
                    category=cat,
                    type=cat.capitalize(),
                    cost=random.uniform(500, 5000),
                    description="Intervention de routine pour maintenir la qualité du gazon."
                )

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {len(pitches)} pitches and logs.'))

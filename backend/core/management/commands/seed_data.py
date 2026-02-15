from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import transaction
from core.models import Organization

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with organizations and users with permissions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            User.objects.filter(is_superuser=False).delete()
            Organization.objects.all().delete()

        self.stdout.write('Creating organizations...')
        pwc, _ = Organization.objects.get_or_create(
            name='PwC',
            defaults={'description': 'Financial & Audit services firm'}
        )
        iconicchain, _ = Organization.objects.get_or_create(
            name='IconicChain',
            defaults={'description': 'Software solution company'}
        )
        nokia, _ = Organization.objects.get_or_create(
            name='Nokia',
            defaults={'description': 'Network & Telecommunications company'}
        )

        upload_perm = Permission.objects.filter(codename='upload', content_type__model='file').first()
        download_perm = Permission.objects.filter(codename='download', content_type__model='file').first()
        view_perm = Permission.objects.filter(codename='view_file', content_type__model='file').first()

        self.stdout.write('Creating users for PwC...')
        miikka = self._create_user('miikka', 'miikka.lehtonen@pwc.com', 'password123', pwc, 'Mikko', 'Lehtonen')
        miikka.user_permissions.add(upload_perm, download_perm, view_perm)
        
        dung = self._create_user('dung', 'dung.ho@pwc.com', 'password123', pwc, 'Dung', 'Ho')
        dung.user_permissions.add(download_perm, view_perm)

        self.stdout.write('Creating users for IconicChain...')
        verneri = self._create_user('verneri', 'verneri.suomalainen@iconicchain.com', 'password123', iconicchain, 'Verneri', 'Suomalainen')
        verneri.user_permissions.add(upload_perm, download_perm, view_perm)
        
        dmitrii = self._create_user('dmitrii', 'dmitrii.shadrichev@iconicchain.com', 'password123', iconicchain, 'Dmitrii', 'Shadrichev')
        dmitrii.user_permissions.add(upload_perm, download_perm, view_perm)

        self.stdout.write('Creating users for Nokia...')
        anna = self._create_user('anna', 'anna.ranta@nokia.com', 'password123', nokia, 'Anna', 'Ranta')
        anna.user_permissions.add(download_perm, view_perm)

        if not User.objects.filter(username='admin').exists():
            self.stdout.write('Creating superuser...')
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@admin.com',
                password='admin123',
                organization=pwc
            )
            self.stdout.write(self.style.SUCCESS(f'Created superuser: admin'))

        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
        self.stdout.write('')
        self.stdout.write('Sample users created:')
        self.stdout.write('  miikka.lehtonen@pwc.com (password123) - Can upload, download, view')
        self.stdout.write('  dung.ho@pwc.com (password123) - Can download, view')
        self.stdout.write('  verneri.suomalainen@iconicchain.com (password123) - Can upload, download, view')
        self.stdout.write('  dmitrii.shadrichev@iconicchain.com (password123) - Can upload, download, view')
        self.stdout.write('  anna.ranta@nokia.com (password123) - Can download, view')
        self.stdout.write('  admin (admin123) - Superuser')

    def _create_user(self, username, email, password, organization, first_name='', last_name=''):
        """Helper method to create or get a user"""
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'organization': organization,
                'first_name': first_name,
                'last_name': last_name,
            }
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f'  Created user: {username}'))
        else:
            self.stdout.write(f'  User {username} already exists')
        return user

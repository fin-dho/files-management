from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from core.models import Organization

User = get_user_model()


class Command(BaseCommand):
    help = 'Create a new user or update an existing user with specified organization and permissions'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username for the user')
        parser.add_argument('email', type=str, help='Email address for the user')
        parser.add_argument('organization', type=str, help='Organization name or ID')
        parser.add_argument('--password', type=str, help='Password (if not provided, will prompt for new users)', default=None)
        parser.add_argument('--update', action='store_true', help='Update existing user instead of creating new one')
        parser.add_argument('--superuser', action='store_true', help='Set as superuser')
        parser.add_argument('--remove-superuser', action='store_true', help='Remove superuser status from existing user')
        parser.add_argument('--upload', action='store_true', help='Grant upload_file permission')
        parser.add_argument('--download', action='store_true', help='Grant download_file permission')
        parser.add_argument('--view', action='store_true', help='Grant view_file permission')
        parser.add_argument('--all-permissions', action='store_true', help='Grant all file permissions')
        parser.add_argument('--remove-upload', action='store_true', help='Remove upload_file permission')
        parser.add_argument('--remove-download', action='store_true', help='Remove download_file permission')
        parser.add_argument('--remove-view', action='store_true', help='Remove view_file permission')
        parser.add_argument('--remove-all-permissions', action='store_true', help='Remove all file permissions')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        org_name_or_id = options['organization']
        password = options['password']
        update_existing = options['update']

        # Validate conflicting options
        if options['superuser'] and options['remove_superuser']:
            raise CommandError('Cannot use both --superuser and --remove-superuser')

        permission_flags = [('upload', 'remove_upload'), ('download', 'remove_download'), ('view', 'remove_view'), ('all_permissions', 'remove_all_permissions')]
        for add_flag, remove_flag in permission_flags:
            if options[add_flag] and options[remove_flag]:
                raise CommandError(f'Cannot use both --{add_flag.replace("_", "-")} and --{remove_flag.replace("_", "-")}')

        if any(options[flag] for flag in ['remove_upload', 'remove_download', 'remove_view', 'remove_all_permissions']) and not update_existing:
            raise CommandError('Permission removal flags can only be used with --update')

        # Get or create organization
        try:
            if org_name_or_id.isdigit():
                organization = Organization.objects.get(id=int(org_name_or_id))
            else:
                organization, created = Organization.objects.get_or_create(name=org_name_or_id)
                if created:
                    self.stdout.write(self.style.SUCCESS(f'Created new organization: {org_name_or_id}'))
        except Organization.DoesNotExist:
            raise CommandError(f'Organization with ID "{org_name_or_id}" does not exist')

        # Check user existence
        existing_user = User.objects.filter(username=username).first()
        if update_existing and not existing_user:
            raise CommandError(f'User "{username}" does not exist. Use without --update to create.')
        elif not update_existing and existing_user:
            raise CommandError(f'User "{username}" already exists. Use --update to update.')

        # Handle password
        if not update_existing and not password:
            from getpass import getpass
            password = getpass('Password: ')
            if password != getpass('Password (again): '):
                raise CommandError('Passwords do not match')

        user_data = {'email': email, 'organization': organization}
        if options['superuser']:
            user_data.update({'is_staff': True, 'is_superuser': True})
        elif options['remove_superuser'] and update_existing:
            user_data.update({'is_staff': False, 'is_superuser': False})

        # Create or update user
        if update_existing:
            for key, value in user_data.items():
                setattr(existing_user, key, value)
            existing_user.save()
            user = existing_user
            action = 'updated'
        else:
            user = (User.objects.create_superuser if options['superuser'] else User.objects.create_user)(
                username=username, password=password, **user_data
            )
            action = 'created'

        self.stdout.write(self.style.SUCCESS(f'Successfully {action} user: {username}'))

        # Handle permissions
        permissions_added, permissions_removed = self._manage_permissions(user, options)

        if permissions_added:
            self.stdout.write(self.style.SUCCESS(f'Granted permissions: {", ".join(permissions_added)}'))
        if permissions_removed:
            self.stdout.write(self.style.SUCCESS(f'Removed permissions: {", ".join(permissions_removed)}'))

        self.stdout.write('')
        self.stdout.write('User details:')
        self.stdout.write(f'  Username: {user.username}')
        self.stdout.write(f'  Email: {user.email}')
        self.stdout.write(f'  Organization: {organization.name}')
        self.stdout.write(f'  Superuser: {user.is_superuser}')
        all_permissions = permissions_added + permissions_removed
        self.stdout.write(f'  Permissions: {", ".join(all_permissions) if all_permissions else "None"}')

    def _manage_permissions(self, user, options):
        """
        Add or remove file-related permissions for the user based on options.
        
        :param self: Description
        :param user: Description
        :param options: Description
        """
        perms = {
            'upload': 'upload',
            'download': 'download',
            'view': 'view_file'
        }
        added = []
        removed = []

        if options['remove_all_permissions']:
            to_remove = [Permission.objects.get(codename=codename, content_type__app_label='core', content_type__model='file') for codename in perms.values()]
            user.user_permissions.remove(*to_remove)
            removed = list(perms.keys())
        else:
            for perm_name, codename in perms.items():
                if options[f'remove_{perm_name}']:
                    perm = Permission.objects.get(codename=codename, content_type__app_label='core', content_type__model='file')
                    user.user_permissions.remove(perm)
                    removed.append(perm_name)

        if options['all_permissions']:
            to_add = [Permission.objects.get(codename=codename, content_type__app_label='core', content_type__model='file') for codename in perms.values()]
            user.user_permissions.add(*to_add)
            added = list(perms.keys())
        else:
            for perm_name, codename in perms.items():
                if options[perm_name]:
                    perm = Permission.objects.get(codename=codename, content_type__app_label='core', content_type__model='file')
                    user.user_permissions.add(perm)
                    added.append(perm_name)

        return added, removed

from django.core.management.base import BaseCommand
from apps.accounts.rbac import seed_roles
class Command(BaseCommand):
    help = 'Initialize CommerceHub managed groups and permissions'
    def handle(self, *args, **options):
        seed_roles()
        self.stdout.write(self.style.SUCCESS('CommerceHub roles initialized'))

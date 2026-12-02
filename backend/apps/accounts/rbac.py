from django.contrib.auth.models import Group, Permission
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.permissions import BasePermission
ROLES = {'Super Admin': ['view_user','change_user','view_auditevent'], 'Store Manager': [], 'Inventory Manager': [], 'Support Staff': [], 'Customer': []}
User = get_user_model()
@transaction.atomic
def seed_roles():
    for name, codes in ROLES.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.set(Permission.objects.filter(content_type__app_label='accounts', codename__in=codes))
    customer = Group.objects.get(name='Customer')
    for user in User.objects.filter(is_superuser=False, groups__isnull=True):
        user.groups.add(customer)

def roles(user):
    return ['Super Admin'] if user.is_superuser else list(user.groups.filter(name__in=ROLES).values_list('name',flat=True))

def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name='Super Admin').exists())
class EnterpriseAccess(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.is_superuser or request.user.groups.filter(name__in=list(ROLES)[:-1]).exists())
class ManageUsers(BasePermission):
    def has_permission(self, request, view):
        return is_admin(request.user) and request.user.has_perm('accounts.change_user')

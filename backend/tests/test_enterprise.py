import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APIClient
from apps.accounts.rbac import seed_roles, ROLES
from apps.accounts.models import AuditEvent
pytestmark=pytest.mark.django_db
@pytest.fixture
def setup():
    U=get_user_model(); root=U.objects.create_superuser('root','root@example.com','Example!1234'); buyer=U.objects.create_user('buyer','buyer@example.com','Example!1234'); seed_roles(); c=APIClient(); c.force_authenticate(root); return c,root,buyer

def test_seed(setup):
    _,_,buyer=setup; seed_roles(); assert Group.objects.filter(name__in=ROLES).count()==5; assert buyer.groups.filter(name='Customer').exists()
def test_customer_denied(setup):
    c,_,buyer=setup; c.force_authenticate(buyer); assert c.get('/api/enterprise/users/').status_code==403; assert c.get('/api/enterprise/dashboard/').status_code==403

def test_stats(setup):
    c,_,_=setup; assert c.get('/api/enterprise/dashboard/').data['total_users']==2

def test_search(setup):
    c,_,_=setup; assert c.get('/api/enterprise/users/?q=buyer&role=Customer&active=true').data['count']==1

def test_assignment_audit(setup):
    c,_,buyer=setup; assert c.patch(f'/api/enterprise/users/{buyer.pk}/',{'role':'Store Manager'},format='json').status_code==200; assert buyer.groups.filter(name='Store Manager').exists(); assert AuditEvent.objects.count()==1

def test_protect_root(setup):
    c,root,_=setup; assert c.patch(f'/api/enterprise/users/{root.pk}/',{'is_active':False},format='json').status_code==403

def test_delegated_escalation(setup):
    c,_,buyer=setup; buyer.groups.add(Group.objects.get(name='Super Admin')); other=get_user_model().objects.create_user('other','other@example.com','Example!1234'); c.force_authenticate(buyer); assert c.patch(f'/api/enterprise/users/{other.pk}/',{'role':'Super Admin'},format='json').status_code==403

def test_deactivate(setup):
    c,_,buyer=setup; assert c.patch(f'/api/enterprise/users/{buyer.pk}/',{'is_active':False},format='json').status_code==200; buyer.refresh_from_db(); assert not buyer.is_active

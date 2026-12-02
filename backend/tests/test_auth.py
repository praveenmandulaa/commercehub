import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from django.core import mail
from django.test import override_settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
pytestmark=pytest.mark.django_db
PW='Strong!Example987'
@pytest.fixture
def user(): return get_user_model().objects.create_user(username='buyer',email='buyer@example.com',password=PW)
@pytest.fixture
def client_auth(user):
    c=APIClient(); r=c.post('/api/auth/login/',{'email':user.email,'password':PW},format='json'); assert r.status_code==200,r.data
    c.credentials(HTTP_AUTHORIZATION='Bearer '+r.data['access']); return c,r.data

def test_register():
    c=APIClient(); d={'username':'newbuyer','email':'new@example.com','password':PW}; assert c.post('/api/auth/register/',d,format='json').status_code==201
    assert c.post('/api/auth/register/',{**d,'username':'other'},format='json').status_code==400

def test_profile(client_auth):
    c,_=client_auth; assert c.patch('/api/auth/profile/',{'first_name':'Buyer','is_staff':True},format='json').status_code==200
    assert not get_user_model().objects.get(username='buyer').is_staff

def test_rotation(client_auth):
    _,t=client_auth; c=APIClient(); d={'refresh':t['refresh']}; assert c.post('/api/auth/refresh/',d,format='json').status_code==200
    assert c.post('/api/auth/refresh/',d,format='json').status_code==401

def test_logout(client_auth):
    c,t=client_auth; assert c.post('/api/auth/logout/',{'refresh':t['refresh']},format='json').status_code==204
    assert APIClient().post('/api/auth/refresh/',{'refresh':t['refresh']},format='json').status_code==401

def test_address_isolation(client_auth):
    c,_=client_auth; r=c.post('/api/auth/addresses/',{'line1':'Road','city':'Hyderabad','state':'Telangana','postal_code':'500001'},format='json'); assert r.status_code==201,r.data
    other=get_user_model().objects.create_user(username='other',email='other@example.com',password=PW); c.force_authenticate(other); assert c.get(f"/api/auth/addresses/{r.data['id']}/").status_code==404

def test_change(client_auth):
    c,t=client_auth; assert c.post('/api/auth/password/change/',{'old_password':PW,'password':'Different!98765'},format='json').status_code==204
    assert APIClient().post('/api/auth/refresh/',{'refresh':t['refresh']},format='json').status_code==401

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
def test_reset(user):
    c=APIClient(); assert c.post('/api/auth/password/reset/',{'email':user.email},format='json').status_code==200; assert len(mail.outbox)==1
    d={'uid':urlsafe_base64_encode(force_bytes(user.pk)),'token':default_token_generator.make_token(user),'password':'Different!98765'}
    assert c.post('/api/auth/password/reset/confirm/',d,format='json').status_code==204
    assert c.post('/api/auth/password/reset/confirm/',d,format='json').status_code==400

def test_protected(): assert APIClient().get('/api/auth/profile/').status_code==401

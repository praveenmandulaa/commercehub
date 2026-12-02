import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction, DatabaseError
from unittest.mock import patch
from rest_framework.test import APIClient
@pytest.fixture
def api():
    return APIClient()
def test_live(api):
    response = api.get('/api/live/')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}
def test_request_id(api):
    a = api.get('/api/live/')['X-Request-ID']
    b = api.get('/api/live/')['X-Request-ID']
    assert len(a) == 32 and a != b
@pytest.mark.django_db
def test_ready(api):
    assert api.get('/api/ready/').json() == {'status': 'ready'}
@pytest.mark.django_db
def test_health(api):
    assert api.get('/api/health/').status_code == 200
@pytest.mark.django_db
def test_unavailable(api):
    with patch('apps.core.views.connection.cursor', side_effect=DatabaseError):
        assert api.get('/api/ready/').status_code == 503
@pytest.mark.django_db
def test_user_password():
    user = get_user_model().objects.create_user(username='alice', email='alice@example.com', password='test-password-123')
    assert user.check_password('test-password-123')
    assert user.password != 'test-password-123'
@pytest.mark.django_db
def test_unique_email():
    User = get_user_model()
    User.objects.create_user(username='a', email='a@example.com')
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.create_user(username='b', email='a@example.com')
@pytest.mark.django_db
def test_superuser():
    user = get_user_model().objects.create_superuser(username='admin', email='admin@example.com', password='test-password-123')
    assert user.is_staff and user.is_superuser
@pytest.mark.django_db
def test_schema(api):
    response = api.get('/api/schema/', HTTP_ACCEPT='application/json')
    assert response.status_code == 200
    assert '/api/live/' in response.json()['paths']
@pytest.mark.django_db
def test_admin_requires_login(api):
    assert api.get('/admin/').status_code == 302

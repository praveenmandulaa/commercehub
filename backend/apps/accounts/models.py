from django.contrib.auth.models import AbstractUser
from django.db import models
class User(AbstractUser):
    email = models.EmailField(unique=True)
    def __str__(self):
        return self.username

class Address(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=40, default='Home')
    line1 = models.CharField(max_length=200)
    line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='India')

class AuditEvent(models.Model):
    actor = models.ForeignKey('accounts.User', null=True, on_delete=models.SET_NULL, related_name='audit_actions')
    target = models.ForeignKey('accounts.User', null=True, on_delete=models.SET_NULL, related_name='audit_targets')
    action = models.CharField(max_length=40)
    detail = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-id']

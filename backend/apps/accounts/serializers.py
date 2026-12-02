from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Address
User = get_user_model()

def check_password(value, user):
    try: validate_password(value, user)
    except ValidationError as exc: raise serializers.ValidationError({'password': exc.messages})

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id','username','email','first_name','last_name')
        read_only_fields = ('id','username','email')

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    class Meta:
        model = User
        fields = ('username','email','password','first_name','last_name')
    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email__iexact=value).exists(): raise serializers.ValidationError('Email already registered.')
        return value
    def validate(self, attrs):
        check_password(attrs['password'], User(**{k:v for k,v in attrs.items() if k != 'password'}))
        return attrs
    def create(self, attrs):
        try:
            with transaction.atomic():
                from django.contrib.auth.models import Group
                user = User.objects.create_user(**attrs)
                group, _ = Group.objects.get_or_create(name="Customer")
                user.groups.add(group)
                return user
        except IntegrityError: raise serializers.ValidationError('Username or email already registered.')

class EmailTokenSerializer(TokenObtainPairSerializer):
    email = serializers.EmailField()
    username_field = 'email'
    def validate(self, attrs):
        email = attrs['email'].strip()
        matches = list(User.objects.filter(email__iexact=email)[:2])
        if len(matches) != 1:
            User().set_password(attrs['password'])
            raise serializers.ValidationError('Invalid credentials.')
        user = authenticate(request=self.context.get('request'), username=matches[0].username, password=attrs['password'])
        if user is None: raise serializers.ValidationError('Invalid credentials.')
        refresh = self.get_token(user)
        return {'refresh': str(refresh), 'access': str(refresh.access_token)}

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ('id','label','line1','line2','city','state','postal_code','country')
        read_only_fields = ('id',)

class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
class ResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()
class ResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

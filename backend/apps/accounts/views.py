from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.db import transaction
from rest_framework import generics, viewsets, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from .serializers import *
User = get_user_model()

def revoke(user):
    for token in OutstandingToken.objects.filter(user=user): BlacklistedToken.objects.get_or_create(token=token)

class PublicAuth(generics.GenericAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'
class Register(PublicAuth):
    serializer_class = RegisterSerializer
    def post(self, request):
        s=self.get_serializer(data=request.data); s.is_valid(raise_exception=True); s.save(); return Response(s.data,status=201)
class Login(TokenObtainPairView):
    serializer_class = EmailTokenSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'
class Refresh(TokenRefreshView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth'
class Profile(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    def get_object(self): return self.request.user
class Addresses(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False): return Address.objects.none()
        return Address.objects.filter(user=self.request.user).order_by('id')
    def perform_create(self, serializer): serializer.save(user=self.request.user)
class Logout(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    def post(self, request):
        s = self.get_serializer(data=request.data); s.is_valid(raise_exception=True)
        try:
            token = RefreshToken(s.validated_data['refresh'])
            if str(token['user_id']) != str(request.user.pk): return Response({'detail':'Invalid token'}, status=400)
            token.blacklist()
        except TokenError: return Response({'detail':'Invalid token'}, status=400)
        return Response(status=204)
class PasswordChange(generics.GenericAPIView):
    serializer_class = PasswordChangeSerializer
    def post(self, request):
        s = self.get_serializer(data=request.data); s.is_valid(raise_exception=True)
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=request.user.pk)
            if not user.check_password(s.validated_data['old_password']): return Response({'detail':'Incorrect password'}, status=400)
            check_password(s.validated_data['password'], user)
            user.set_password(s.validated_data['password']); user.save(update_fields=['password']); revoke(user)
        return Response(status=204)
class ResetRequest(PublicAuth):
    serializer_class = ResetRequestSerializer
    throttle_scope = 'reset'
    def post(self, request):
        s = self.get_serializer(data=request.data); s.is_valid(raise_exception=True)
        users = list(User.objects.filter(email__iexact=s.validated_data['email'], is_active=True)[:2])
        if len(users)==1 and users[0].has_usable_password():
            u=users[0]; uid=urlsafe_base64_encode(force_bytes(u.pk)); token=default_token_generator.make_token(u)
            send_mail('CommerceHub password reset', f'{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}', settings.DEFAULT_FROM_EMAIL, [u.email])
        return Response({'detail':'If the account exists, a reset link has been sent.'})
class ResetConfirm(PublicAuth):
    serializer_class = ResetConfirmSerializer
    throttle_scope = 'reset'
    def post(self, request):
        s=self.get_serializer(data=request.data); s.is_valid(raise_exception=True); d=s.validated_data
        with transaction.atomic():
            try: u=User.objects.select_for_update().get(pk=force_str(urlsafe_base64_decode(d['uid'])), is_active=True)
            except (ValueError, TypeError, OverflowError, UnicodeError, User.DoesNotExist): return Response({'detail':'Invalid reset link'}, status=400)
            if not default_token_generator.check_token(u,d['token']): return Response({'detail':'Invalid reset link'}, status=400)
            check_password(d['password'],u); u.set_password(d['password']); u.save(update_fields=['password']); revoke(u)
        return Response(status=204)

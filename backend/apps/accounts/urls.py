from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
router = DefaultRouter(); router.register('addresses', views.Addresses, basename='address')
urlpatterns = [path('register/',views.Register.as_view()),path('login/',views.Login.as_view()),path('refresh/',views.Refresh.as_view()),path('logout/',views.Logout.as_view()),path('profile/',views.Profile.as_view()),path('password/change/',views.PasswordChange.as_view()),path('password/reset/',views.ResetRequest.as_view()),path('password/reset/confirm/',views.ResetConfirm.as_view()),path('',include(router.urls))]

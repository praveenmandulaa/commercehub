from django.contrib import admin
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from apps.core.views import live, ready
admin.site.site_header = 'CommerceHub Administration'
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', ready, name='health'),
    path('api/live/', live, name='live'),
    path('api/ready/', ready, name='ready'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

from django.urls import path
from . import enterprise as e
urlpatterns=[path('access/',e.Access.as_view()),path('dashboard/',e.Dashboard.as_view()),path('matrix/',e.Matrix.as_view()),path('users/',e.Users.as_view()),path('users/<int:pk>/',e.UpdateUser.as_view()),path('audit/',e.Audit.as_view())]

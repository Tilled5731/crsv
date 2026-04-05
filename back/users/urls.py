from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('users/', views.get_users, name='get_users'),
    path('profile/<str:login>/', views.get_profile, name='get_profile'),
    path('profile/<str:login>/edit/', views.edit_profile, name='edit_profile'),
]
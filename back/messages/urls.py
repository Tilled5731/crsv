from django.urls import path
from . import views

urlpatterns = [
    path('<int:message_id>/', views.get_message, name='get_message'),
    path('<int:message_id>/edit/', views.edit_message, name='edit_message'),
    path('<int:message_id>/delete/', views.delete_message, name='delete_message'),
]
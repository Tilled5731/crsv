from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_user_chats, name='get_user_chats'),
    path('new_private_chat/', views.create_private_chat, name='create_private_chat'),
    path('create_chat/', views.create_chat, name='create_chat'),
    path('<uuid:uuid>/', views.get_chat, name='get_chat'),
    path('<uuid:uuid>/edit/', views.edit_chat, name='edit_chat'),
    path('<uuid:uuid>/users/', views.get_chat_users, name='get_chat_users'),
    path('<uuid:uuid>/users/remove/', views.remove_user_from_chat, name='remove_user_from_chat'),
    path('<uuid:uuid>/add_users/', views.get_users_to_add, name='get_users_to_add'),
    path('<uuid:uuid>/add_users/add/', views.add_users_to_chat, name='add_users_to_chat'),
    path('<uuid:uuid>/messages/', views.get_chat_messages, name='get_chat_messages'),
    path('<uuid:uuid>/send_message/', views.send_message, name='send_message'),
    path('<uuid:uuid>/mark_read/', views.mark_messages_read, name='mark_messages_read'),
    path('<uuid:uuid>/delete/', views.delete_chat, name='delete_chat'),
    path('<uuid:uuid>/leave/', views.leave_chat, name='leave_chat'),
]
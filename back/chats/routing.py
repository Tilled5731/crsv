from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/online/$', consumers.OnlineConsumer.as_asgi()),
    re_path(r'ws/chats/$', consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/chat/(?P<chat_uuid>[^/]+)/$', consumers.ChatRoomConsumer.as_asgi()),
]

print("WebSocket URL patterns loaded:", websocket_urlpatterns)
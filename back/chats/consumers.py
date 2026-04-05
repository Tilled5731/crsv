import json
import os
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from tokens.models import UserToken
from .models import Chat, ChatUser
from messages.models import Message

online_users = {}


class OnlineConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        query_string = self.scope['query_string'].decode('utf-8')
        token = None
        if 'token=' in query_string:
            token = query_string.split('token=')[1].split('&')[0]
        
        if not token:
            await self.close()
            return
        
        user = await self.get_user_by_token(token)
        if not user:
            await self.close()
            return
        
        self.user_login = user.login
        self.channel_name = self.channel_name
        
        online_users[self.channel_name] = self.user_login
        
        await self.accept()
        
        await self.send(text_data=json.dumps({
            'type': 'online_list',
            'users': list(online_users.values())
        }))
        
        await self.channel_layer.group_send(
            'online_group',
            {
                'type': 'user_online',
                'login': self.user_login
            }
        )
        
        await self.channel_layer.group_add('online_group', self.channel_name)
    
    async def disconnect(self, close_code):
        if self.channel_name in online_users:
            del online_users[self.channel_name]
        
        await self.channel_layer.group_send(
            'online_group',
            {
                'type': 'user_offline',
                'login': self.user_login
            }
        )
        
        await self.channel_layer.group_discard('online_group', self.channel_name)
    
    async def user_online(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_online',
            'login': event['login']
        }))
    
    async def user_offline(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_offline',
            'login': event['login']
        }))
    
    @database_sync_to_async
    def get_user_by_token(self, token):
        try:
            user_token = UserToken.objects.get(token=token)
            if user_token.end_date and user_token.end_date > timezone.now():
                return user_token.user_id
            return None
        except UserToken.DoesNotExist:
            return None


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        query_string = self.scope['query_string'].decode('utf-8')
        token = None
        if 'token=' in query_string:
            token = query_string.split('token=')[1].split('&')[0]
        
        if not token:
            await self.close()
            return
        
        user = await self.get_user_by_token(token)
        if not user:
            await self.close()
            return
        
        self.user = user
        self.user_login = user.login
        self.user_id = user.id
        
        await self.accept()
        
        await self.channel_layer.group_add(f'user_{self.user_id}', self.channel_name)
        await self.channel_layer.group_add('chats_group', self.channel_name)
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(f'user_{self.user_id}', self.channel_name)
        await self.channel_layer.group_discard('chats_group', self.channel_name)
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')
        
        if action == 'ping':
            await self.send(text_data=json.dumps({'type': 'pong'}))
    
    async def chat_created(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_created',
            'chat': event['chat']
        }))

    async def chat_new_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'chat_uuid': event['chat_uuid'],
            'message': event['message']
        }))
    
    async def chat_deleted(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_deleted',
            'chat_uuid': event['chat_uuid']
        }))
    
    async def user_removed(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_removed',
            'chat_uuid': event['chat_uuid']
        }))
    
    async def user_added(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_added',
            'chat': event['chat']
        }))
    
    async def chat_updated(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_updated',
            'chat_uuid': event['chat_uuid'],
            'name': event.get('name'),
            'image': event.get('image')
        }))

    async def users_added_to_chat(self, event):
        await self.send(text_data=json.dumps({
            'type': 'users_added_to_chat',
            'chat': event['chat'],
            'users': event.get('users', [])
        }))
    
    async def user_added(self, event):
        await self.send(text_data=json.dumps({
            'type': 'user_added',
            'chat': event['chat']
        }))
    
    @database_sync_to_async
    def get_user_by_token(self, token):
        try:
            user_token = UserToken.objects.get(token=token)
            if user_token.end_date and user_token.end_date > timezone.now():
                return user_token.user_id
            return None
        except UserToken.DoesNotExist:
            return None


class ChatRoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.chat_uuid = self.scope['url_route']['kwargs']['chat_uuid']
        
        query_string = self.scope['query_string'].decode('utf-8')
        token = None
        if 'token=' in query_string:
            token = query_string.split('token=')[1].split('&')[0]
        
        if not token:
            await self.close()
            return
        
        user = await self.get_user_by_token(token)
        if not user:
            await self.close()
            return
        
        chat = await self.get_chat(self.chat_uuid)
        if not chat:
            await self.close()
            return
        
        if not await self.is_chat_member(chat, user):
            await self.close()
            return
        
        self.user = user
        self.user_login = user.login
        self.user_id = user.id
        self.chat = chat
        self.room_group_name = f'chat_{self.chat_uuid}'
        
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')
        
        if action == 'ping':
            await self.send(text_data=json.dumps({'type': 'pong'}))
        
        elif action == 'new_message':
            text = data.get('text', '')
            answer_to = data.get('answer_to', 0)
            reply_to = data.get('reply_to', 0)
            
            message = await self.save_message(text, answer_to, reply_to)
            if message:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {'type': 'new_message', 'message': message}
                )
        
        elif action == 'edit_message':
            message_id = data.get('message_id')
            new_text = data.get('new_text', '')
            
            success = await self.edit_message_db(message_id, new_text)
            if success:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {'type': 'edit_message', 'message_id': message_id, 'text': new_text}
                )
        
        elif action == 'delete_message':
            message_id = data.get('message_id')
            
            success = await self.delete_message_db(message_id)
            if success:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {'type': 'delete_message', 'message_id': message_id}
                )
    
    async def new_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'message': event['message']
        }))
        
        await self.channel_layer.group_send(
            'chats_group',
            {
                'type': 'chat_new_message',
                'chat_uuid': str(self.chat.uuid),
                'message': event['message']
            }
        )
    
    async def edit_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'edit_message',
            'message_id': event['message_id'],
            'text': event['text']
        }))
    
    async def delete_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'delete_message',
            'message_id': event['message_id']
        }))
    
    @database_sync_to_async
    def get_user_by_token(self, token):
        try:
            user_token = UserToken.objects.get(token=token)
            if user_token.end_date and user_token.end_date > timezone.now():
                return user_token.user_id
            return None
        except UserToken.DoesNotExist:
            return None
    
    @database_sync_to_async
    def get_chat(self, chat_uuid):
        try:
            return Chat.objects.get(uuid=chat_uuid)
        except Chat.DoesNotExist:
            return None
    
    @database_sync_to_async
    def is_chat_member(self, chat, user):
        return ChatUser.objects.filter(chat=chat, user=user).exists()
    
    @database_sync_to_async
    def save_message(self, text, answer_to, reply_to):
        try:
            with transaction.atomic():
                message = Message.objects.create(
                    chat=self.chat,
                    user=self.user,
                    text=text,
                    type='text',
                    answer_to=answer_to,
                    reply_to=reply_to
                )
                
                self.chat.last_message_id = message.id
                self.chat.save()
                
                chat_user = ChatUser.objects.get(chat=self.chat, user=self.user)
                chat_user.last_message_read = message.id
                chat_user.save()
                
                display_name = self.user.full_name
                if self.chat.type == Chat.Type.CHANNEL:
                    display_name = self.chat.name
                
                return {
                    'id': message.id,
                    'user_login': self.user.login,
                    'user_full_name': display_name,
                    'type': message.type,
                    'text': message.text,
                    'created_at': message.created_at.isoformat(),
                    'reply_to': message.reply_to,
                    'answer_to': message.answer_to
                }
        except Exception as e:
            return None
    
    @database_sync_to_async
    def edit_message_db(self, message_id, new_text):
        try:
            message = Message.objects.get(id=message_id, chat=self.chat, user=self.user)
            message.text = new_text
            message.save()
            return True
        except Message.DoesNotExist:
            return False
    
    @database_sync_to_async
    def delete_message_db(self, message_id):
        try:
            message = Message.objects.get(id=message_id, chat=self.chat, user=self.user)
            for file_obj in message.files.all():
                file_path = os.path.join(settings.MEDIA_ROOT, file_obj.path)
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except OSError:
                        pass
            message.delete()
            return True
        except Message.DoesNotExist:
            return False
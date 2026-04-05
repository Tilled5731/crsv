import os
import secrets
import shutil
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from tokens.decorators import token_required
from messages.models import Message, MessageFile
from users.models import User
from .models import Chat, ChatUser

def send_chat_update(action, chat, affected_users=None):
    channel_layer = get_channel_layer()
    
    if action == 'created':
        chat_data = {
            'uuid': str(chat.uuid),
            'type': chat.type,
            'name': chat.name,
            'image': chat.image,
        }
        async_to_sync(channel_layer.group_send)(
            'chats_group',
            {
                'type': 'chat_created',
                'chat': chat_data
            }
        )
    
    elif action == 'deleted':
        async_to_sync(channel_layer.group_send)(
            'chats_group',
            {
                'type': 'chat_deleted',
                'chat_uuid': str(chat.uuid)
            }
        )
    
    elif action == 'updated':
        async_to_sync(channel_layer.group_send)(
            'chats_group',
            {
                'type': 'chat_updated',
                'chat_uuid': str(chat.uuid),
                'name': chat.name,
                'image': chat.image
            }
        )

@api_view(['POST'])
@token_required
def create_private_chat(request):
    login = request.data.get('login')
    
    if not login:
        return Response({
            'status': 'not ok',
            'error': 'Не указан логин пользователя'
        })
    
    try:
        other_user = User.objects.get(login=login)
    except User.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Пользователь не найден'
        })
    
    current_user = request.user
    
    if current_user.login == other_user.login:
        return Response({
            'status': 'not ok',
            'error': 'Нельзя создать чат с самим собой'
        })
    
    existing_chat = None
    user_chats = ChatUser.objects.filter(user=current_user, chat__type=Chat.Type.PERSONAL)
    
    for cu in user_chats:
        if cu.chat.members.filter(user=other_user).exists():
            existing_chat = cu.chat
            break
    
    if existing_chat:
        other_member = existing_chat.members.exclude(user=current_user).first()
        return Response({
            'status': 'ok',
            'message': 'Чат уже существует',
            'chat': {
                'uuid': existing_chat.uuid,
                'type': existing_chat.type,
                'name': other_member.user.full_name if other_member else None,
                'image': other_member.user.image if other_member else None,
                'other_user_login': other_user.login,
                'other_user_full_name': other_user.full_name,
                'other_user_image': other_user.image
            }
        })
    
    with transaction.atomic():
        chat = Chat.objects.create(
            type=Chat.Type.PERSONAL,
            name=None
        )
        
        ChatUser.objects.create(chat=chat, user=current_user, role=ChatUser.Role.ADMIN)
        ChatUser.objects.create(chat=chat, user=other_user, role=ChatUser.Role.ADMIN)
    
    channel_layer = get_channel_layer()
    
    chat_data_for_current = {
        'uuid': str(chat.uuid),
        'type': chat.type,
        'name': other_user.full_name,
        'image': other_user.image,
        'other_user_login': other_user.login,
        'other_user_full_name': other_user.full_name,
        'other_user_image': other_user.image
    }
    
    chat_data_for_other = {
        'uuid': str(chat.uuid),
        'type': chat.type,
        'name': current_user.full_name,
        'image': current_user.image,
        'other_user_login': current_user.login,
        'other_user_full_name': current_user.full_name,
        'other_user_image': current_user.image
    }
    
    async_to_sync(channel_layer.group_send)(
        f'user_{current_user.id}',
        {
            'type': 'chat_created',
            'chat': chat_data_for_current
        }
    )
    
    async_to_sync(channel_layer.group_send)(
        f'user_{other_user.id}',
        {
            'type': 'chat_created',
            'chat': chat_data_for_other
        }
    )
    
    return Response({
        'status': 'ok',
        'message': 'Чат создан',
        'chat': {
            'uuid': chat.uuid,
            'type': chat.type,
            'name': other_user.full_name,
            'image': other_user.image,
            'other_user_login': other_user.login,
            'other_user_full_name': other_user.full_name,
            'other_user_image': other_user.image
        }
    })


@api_view(['GET'])
@token_required
def get_user_chats(request):
    current_user = request.user
    
    chat_users = ChatUser.objects.filter(user=current_user).select_related('chat')
    
    chats = []
    for cu in chat_users:
        chat = cu.chat
        
        chat_name = chat.name
        chat_image = chat.image
        other_user_data = None
        
        if chat.type == Chat.Type.PERSONAL:
            other_member = chat.members.exclude(user=current_user).first()
            if other_member:
                chat_name = other_member.user.full_name
                chat_image = other_member.user.image
                other_user_data = {
                    'login': other_member.user.login,
                    'full_name': other_member.user.full_name,
                    'image': other_member.user.image
                }
        
        last_message = None
        last_message_date = None
        if chat.last_message_id:
            try:
                last_msg = Message.objects.filter(id=chat.last_message_id).select_related('user').first()
                if last_msg:
                    last_message = {
                        'id': last_msg.id,
                        'type': last_msg.type,
                        'text': last_msg.text,
                        'user_login': last_msg.user.login if last_msg.user else None,
                        'created_at': last_msg.created_at.isoformat()
                    }
                    last_message_date = last_msg.created_at
                    if last_msg.type == 'file':
                        file = last_msg.files.first()
                        if file:
                            last_message['file'] = {
                                'file_name': file.file_name,
                                'path': file.path
                            }
            except:
                pass
        
        unread_count = 0
        if chat.last_message_id:
            if cu.last_message_read:
                unread_count = Message.objects.filter(
                    chat=chat,
                    id__gt=cu.last_message_read
                ).count()
            else:
                unread_count = Message.objects.filter(chat=chat).count()
        
        chats.append({
            'uuid': chat.uuid,
            'type': chat.type,
            'name': chat_name,
            'image': chat_image,
            'last_message': last_message,
            'last_message_date': last_message_date.isoformat() if last_message_date else None,
            'unread_count': unread_count,
            'other_user': other_user_data,
            'role': cu.role
        })
    
    chats.sort(key=lambda x: (x.get('last_message_date') is None, x.get('last_message_date', '')), reverse=False)
    chats.reverse()
    
    return Response({
        'status': 'ok',
        'chats': chats
    })

@api_view(['POST'])
@token_required
def create_chat(request):
    chat_type = request.data.get('type')
    name = request.data.get('name')
    
    if not name:
        return Response({
            'status': 'not ok',
            'error': 'Не указано название чата'
        })
    
    if chat_type not in [Chat.Type.GROUP, Chat.Type.CHANNEL]:
        return Response({
            'status': 'not ok',
            'error': 'Неверный тип чата'
        })
    
    current_user = request.user
    
    image_path = None
    if 'image' in request.FILES:
        image_file = request.FILES['image']
        ext = image_file.name.split('.')[-1].lower()
        random_name = secrets.token_urlsafe(32)
        filename = f"chats/{random_name}.{ext}"
        path = default_storage.save(filename, ContentFile(image_file.read()))
        image_path = path
    
    with transaction.atomic():
        chat = Chat.objects.create(
            type=chat_type,
            name=name,
            image=image_path
        )
        
        ChatUser.objects.create(chat=chat, user=current_user, role=ChatUser.Role.ADMIN)
    
    return Response({
        'status': 'ok',
        'message': 'Чат создан',
        'chat': {
            'uuid': chat.uuid,
            'type': chat.type,
            'name': chat.name
        }
    })

@api_view(['PUT'])
@token_required
def edit_chat(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Чат не найден'
        })
    
    if chat.type == Chat.Type.PERSONAL:
        return Response({
            'status': 'not ok',
            'error': 'Приватные чаты нельзя редактировать'
        })
    
    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Нет доступа к чату'
        })
    
    if chat_user.role != ChatUser.Role.ADMIN:
        return Response({
            'status': 'not ok',
            'error': 'Только администраторы могут редактировать чат'
        })
    
    if 'name' in request.data:
        chat.name = request.data['name']
    
    if request.data.get('remove_image') == 'true':
        if chat.image and chat.image != '' and chat.image != 'null':
            old_image_path = os.path.join(settings.MEDIA_ROOT, chat.image)
            if os.path.exists(old_image_path):
                try:
                    os.remove(old_image_path)
                except OSError:
                    pass
        chat.image = None
    
    elif 'image' in request.FILES:
        image_file = request.FILES['image']
        
        if chat.image and chat.image != '' and chat.image != 'null':
            old_image_path = os.path.join(settings.MEDIA_ROOT, chat.image)
            if os.path.exists(old_image_path):
                try:
                    os.remove(old_image_path)
                except OSError:
                    pass
        
        ext = image_file.name.split('.')[-1].lower()
        random_name = secrets.token_urlsafe(32)
        filename = f"chats/{random_name}.{ext}"
        path = default_storage.save(filename, ContentFile(image_file.read()))
        chat.image = path
    
    chat.save()
    
    send_chat_update('updated', chat)
    
    return Response({
        'status': 'ok',
        'message': 'Чат обновлён',
        'chat': {
            'uuid': chat.uuid,
            'type': chat.type,
            'name': chat.name,
            'image': chat.image
        }
    })

@api_view(['GET'])
@token_required
def get_chat(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Чат не найден'
        })
    
    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        if chat.type == Chat.Type.CHANNEL:
            last_message = None
            try:
                last_message = Message.objects.filter(chat=chat).order_by('-id').first()
            except:
                pass
            
            chat_user = ChatUser.objects.create(
                chat=chat,
                user=request.user,
                role=ChatUser.Role.MEMBER
            )
            
            if last_message:
                chat_user.last_message_read = last_message.id
                chat_user.save()
            
            channel_layer = get_channel_layer()
            chat_data = {
                'uuid': str(chat.uuid),
                'type': chat.type,
                'name': chat.name,
                'image': chat.image,
            }
            async_to_sync(channel_layer.group_send)(
                f'user_{request.user.id}',
                {
                    'type': 'chat_created',
                    'chat': chat_data
                }
            )
        else:
            return Response({
                'status': 'not ok',
                'error': 'Нет доступа к чату'
            }, status=403)
    
    chat_name = chat.name
    chat_image = chat.image
    
    if chat.type == Chat.Type.PERSONAL:
        other_member = chat.members.exclude(user=request.user).first()
        if other_member:
            chat_name = other_member.user.full_name
            chat_image = other_member.user.image
    
    return Response({
        'status': 'ok',
        'chat': {
            'uuid': chat.uuid,
            'type': chat.type,
            'name': chat_name,
            'image': chat_image,
            'role': chat_user.role
        }
    })

@api_view(['GET'])
@token_required
def get_chat_users(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})

    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Нет доступа'})

    members = ChatUser.objects.filter(chat=chat).select_related('user')

    users = []
    for m in members:
        users.append({
            'login': m.user.login,
            'full_name': m.user.full_name,
            'image': m.user.image,
            'role': m.role
        })

    return Response({
        'status': 'ok',
        'users': users,
        'is_admin': chat_user.role == ChatUser.Role.ADMIN
    })

@api_view(['POST'])
@token_required
def remove_user_from_chat(request, uuid):
    login = request.data.get('login')

    if not login:
        return Response({'status': 'not ok', 'error': 'Не указан логин'})

    try:
        chat = Chat.objects.get(uuid=uuid)
        target_user = User.objects.get(login=login)
    except (Chat.DoesNotExist, User.DoesNotExist):
        return Response({'status': 'not ok', 'error': 'Ошибка данных'})
    
    if chat.type == Chat.Type.PERSONAL:
        return Response({
            'status': 'not ok',
            'error': 'Нельзя удалять пользователей из приватного чата'
        })

    try:
        current = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Нет доступа'})

    if current.role != ChatUser.Role.ADMIN:
        return Response({'status': 'not ok', 'error': 'Только админ'})

    if request.user == target_user:
        return Response({'status': 'not ok', 'error': 'Нельзя удалить себя'})

    try:
        target = ChatUser.objects.get(chat=chat, user=target_user)
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Пользователь не в чате'})

    target.delete()
    
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'chats_group',
        {
            'type': 'user_removed',
            'chat_uuid': str(chat.uuid),
            'user_login': target_user.login
        }
    )

    return Response({'status': 'ok'})

@api_view(['GET'])
@token_required
def get_users_to_add(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})

    if chat.type not in [Chat.Type.GROUP, Chat.Type.CHANNEL]:
        return Response({'status': 'not ok', 'error': 'Только для групп и каналов'})

    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Нет доступа'})

    if chat_user.role != ChatUser.Role.ADMIN:
        return Response({'status': 'not ok', 'error': 'Только администраторы могут добавлять пользователей'})

    existing_ids = ChatUser.objects.filter(chat=chat).values_list('user_id', flat=True)

    users = User.objects.exclude(id__in=existing_ids)

    result = []
    for u in users:
        result.append({
            'login': u.login,
            'full_name': u.full_name,
            'image': u.image
        })

    return Response({
        'status': 'ok',
        'users': result
    })

@api_view(['POST'])
@token_required
def add_users_to_chat(request, uuid):
    logins = request.data.get('logins')

    if not logins or not isinstance(logins, list):
        return Response({'status': 'not ok', 'error': 'Неверные данные'})

    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})

    if chat.type not in [Chat.Type.GROUP, Chat.Type.CHANNEL]:
        return Response({'status': 'not ok', 'error': 'Только для групп и каналов'})

    try:
        current = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Нет доступа'})

    if current.role != ChatUser.Role.ADMIN:
        return Response({'status': 'not ok', 'error': 'Только администраторы могут добавлять пользователей'})

    existing_ids = set(ChatUser.objects.filter(chat=chat).values_list('user_id', flat=True))

    users = User.objects.filter(login__in=logins)
    added_users = []
    channel_layer = get_channel_layer()
    
    last_message = None
    try:
        last_message = Message.objects.filter(chat=chat).order_by('-id').first()
    except:
        pass

    for user in users:
        if user.id not in existing_ids:
            chat_user = ChatUser.objects.create(
                chat=chat,
                user=user,
                role=ChatUser.Role.MEMBER
            )
            
            if last_message:
                chat_user.last_message_read = last_message.id
                chat_user.save()
            
            added_users.append(user)
            
            chat_data = {
                'uuid': str(chat.uuid),
                'type': chat.type,
                'name': chat.name,
                'image': chat.image,
            }
            
            async_to_sync(channel_layer.group_send)(
                f'user_{user.id}',
                {
                    'type': 'user_added',
                    'chat': chat_data
                }
            )
    
    if added_users:
        async_to_sync(channel_layer.group_send)(
            f'user_{request.user.id}',
            {
                'type': 'users_added_to_chat',
                'chat': {
                    'uuid': str(chat.uuid),
                    'type': chat.type,
                    'name': chat.name,
                    'image': chat.image,
                },
                'users': [{'login': u.login, 'full_name': u.full_name} for u in added_users]
            }
        )

    return Response({'status': 'ok'})

def get_file_type(filename):
    ext = filename.split('.')[-1].lower()
    image_extensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg']
    if ext in image_extensions:
        return 'img'
    return 'oth'


@api_view(['GET'])
@token_required
def get_chat_messages(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})
    
    if not chat.members.filter(user=request.user).exists():
        if chat.type == Chat.Type.CHANNEL:
            last_message = None
            try:
                last_message = Message.objects.filter(chat=chat).order_by('-id').first()
            except:
                pass
            
            chat_user = ChatUser.objects.create(
                chat=chat,
                user=request.user,
                role=ChatUser.Role.MEMBER
            )
            
            if last_message:
                chat_user.last_message_read = last_message.id
                chat_user.save()
        else:
            return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    current_chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    last_read_id = current_chat_user.last_message_read
    
    other_chat_user = None
    if chat.type == Chat.Type.PERSONAL:
        other_chat_user = chat.members.exclude(user=request.user).first()
    
    all_chat_users = []
    if chat.type != Chat.Type.PERSONAL:
        all_chat_users = list(chat.members.exclude(user=request.user).values_list('user_id', 'last_message_read'))
    
    messages = Message.objects.filter(chat=chat).select_related('user').prefetch_related('files').order_by('created_at')
    
    result = []
    for msg in messages:
        is_read = False
        
        if chat.type == Chat.Type.PERSONAL:
            if msg.user == request.user and other_chat_user:
                other_last_read = other_chat_user.last_message_read
                is_read = other_last_read and msg.id <= other_last_read
            elif msg.user != request.user:
                is_read = True
        else:
            if msg.user == request.user:
                for user_id, last_read in all_chat_users:
                    if last_read and msg.id <= last_read:
                        is_read = True
                        break
            else:
                is_read = True
        
        display_name = msg.user.full_name if msg.user else None
        if chat.type == Chat.Type.CHANNEL:
            display_name = chat.name
        
        msg_data = {
            'id': msg.id,
            'user_login': msg.user.login if msg.user else None,
            'user_full_name': display_name,
            'type': msg.type,
            'text': msg.text,
            'created_at': msg.created_at.isoformat(),
            'formatted_date': msg.created_at.strftime('%d.%m.%Y %H:%M'),
            'reply_to': msg.reply_to,
            'answer_to': msg.answer_to,
            'is_read': is_read,
            'is_new': last_read_id and msg.id > last_read_id if last_read_id else False
        }
        
        if msg.type == 'file':
            file = msg.files.first()
            if file:
                msg_data['file'] = {
                    'id': file.id,
                    'path': file.path,
                    'file_name': file.file_name,
                    'file_size': file.file_size,
                    'type': file.type
                }
        
        result.append(msg_data)
    
    return Response({
        'status': 'ok',
        'messages': result,
        'last_read_id': last_read_id
    })

@api_view(['POST'])
@token_required
def send_message(request, uuid):
    
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})
    
    if not chat.members.filter(user=request.user).exists():
        return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    if chat.type == Chat.Type.CHANNEL:
        try:
            chat_user = ChatUser.objects.get(chat=chat, user=request.user)
            if chat_user.role != ChatUser.Role.ADMIN:
                return Response({'status': 'not ok', 'error': 'Только администраторы могут отправлять сообщения в канал'})
        except ChatUser.DoesNotExist:
            return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    text = request.data.get('text', '').strip()
    file = request.FILES.get('file')
    forwarded_file_path = request.data.get('forwarded_file_path')
    forwarded_file_name = request.data.get('forwarded_file_name')
    forwarded_file_size = request.data.get('forwarded_file_size')
    forwarded_file_type = request.data.get('forwarded_file_type')
    answer_to = int(request.data.get('answer_to', 0))
    reply_to = int(request.data.get('reply_to', 0))
    
    if not text and not file and not forwarded_file_path and not reply_to:
        return Response({'status': 'not ok', 'error': 'Нет текста или файла'})
    
    with transaction.atomic():
        if file:
            file_type = get_file_type(file.name)
            original_name = file.name
            ext = original_name.split('.')[-1].lower()
            random_name = secrets.token_urlsafe(32)
            filename = f"messages/{chat.uuid}/{random_name}.{ext}"
            path = default_storage.save(filename, ContentFile(file.read()))
            
            message = Message.objects.create(
                chat=chat,
                user=request.user,
                text=text if text else None,
                type='file',
                answer_to=answer_to if answer_to != 0 else None,
                reply_to=reply_to if reply_to != 0 else None
            )
            
            MessageFile.objects.create(
                message=message,
                path=path,
                type=file_type,
                file_name=original_name,
                file_size=file.size
            )
        elif forwarded_file_path:
            message = Message.objects.create(
                chat=chat,
                user=request.user,
                text=text if text else None,
                type='file',
                answer_to=answer_to if answer_to != 0 else None,
                reply_to=reply_to if reply_to != 0 else None
            )
            
            MessageFile.objects.create(
                message=message,
                path=forwarded_file_path,
                type=forwarded_file_type,
                file_name=forwarded_file_name,
                file_size=int(forwarded_file_size)
            )
        else:
            message = Message.objects.create(
                chat=chat,
                user=request.user,
                text=text if text else None,
                type='text',
                answer_to=answer_to if answer_to != 0 else None,
                reply_to=reply_to if reply_to != 0 else None
            )
        
        chat.last_message_id = message.id
        chat.save()
        
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
        chat_user.last_message_read = message.id
        chat_user.save()
    
    try:
        channel_layer = get_channel_layer()
        
        display_name = request.user.full_name
        if chat.type == Chat.Type.CHANNEL:
            display_name = chat.name
        
        message_data = {
            'id': message.id,
            'user_login': request.user.login,
            'user_full_name': display_name,
            'type': message.type,
            'text': message.text,
            'created_at': message.created_at.isoformat(),
            'reply_to': message.reply_to,
            'answer_to': message.answer_to,
        }
        
        if message.type == 'file':
            file_obj = message.files.first()
            if file_obj:
                message_data['file'] = {
                    'id': file_obj.id,
                    'path': file_obj.path,
                    'file_name': file_obj.file_name,
                    'file_size': file_obj.file_size,
                    'type': file_obj.type
                }
        
        async_to_sync(channel_layer.group_send)(
            f'chat_{chat.uuid}',
            {
                'type': 'new_message',
                'message': message_data
            }
        )
        
        async_to_sync(channel_layer.group_send)(
            'chats_group',
            {
                'type': 'chat_new_message',
                'chat_uuid': str(chat.uuid),
                'message': message_data
            }
        )
    except Exception as e:
        return None
    
    return Response({
        'status': 'ok',
        'message': 'Сообщение отправлено',
        'message_id': message.id
    })

@api_view(['POST'])
@token_required
def mark_messages_read(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})
    
    if not chat.members.filter(user=request.user).exists():
        return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    last_read_id = request.data.get('last_read_id')
    if not last_read_id:
        return Response({'status': 'not ok', 'error': 'Не указан ID последнего прочитанного сообщения'})
    
    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
        chat_user.last_message_read = last_read_id
        chat_user.save()
    except ChatUser.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Пользователь не в чате'})
    
    return Response({'status': 'ok', 'message': 'Сообщения отмечены как прочитанные'})


@api_view(['DELETE'])
@token_required
def delete_chat(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Чат не найден'
        }, status=404)
    
    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Нет доступа к чату'
        }, status=403)
    
    if chat.type != Chat.Type.PERSONAL:
        if chat_user.role != ChatUser.Role.ADMIN:
            return Response({
                'status': 'not ok',
                'error': 'Только администраторы могут удалять этот чат'
            }, status=403)
    
    if chat.image and chat.image != '' and chat.image != 'null':
        image_path = os.path.join(settings.MEDIA_ROOT, chat.image)
        if os.path.exists(image_path):
            try:
                os.remove(image_path)
            except OSError as e:
                return None
    
    chat_files_path = os.path.join(settings.MEDIA_ROOT, 'messages', str(chat.uuid))
    
    for msg in Message.objects.filter(chat=chat):
        for file_obj in msg.files.all():
            file_path = os.path.join(settings.MEDIA_ROOT, file_obj.path)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    pass
    
    if os.path.exists(chat_files_path):
        try:
            shutil.rmtree(chat_files_path)
        except OSError as e:
            return None
    
    ChatUser.objects.filter(chat=chat).delete()
    
    chat.delete()
    
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'chats_group',
        {
            'type': 'chat_deleted',
            'chat_uuid': str(chat.uuid)
        }
    )
    
    return Response({
        'status': 'ok',
        'message': 'Чат удалён'
    })

@api_view(['POST'])
@token_required
def leave_chat(request, uuid):
    try:
        chat = Chat.objects.get(uuid=uuid)
    except Chat.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Чат не найден'
        }, status=404)
    
    if chat.type == Chat.Type.PERSONAL:
        return Response({
            'status': 'not ok',
            'error': 'Нельзя покинуть личный чат'
        }, status=400)
    
    try:
        chat_user = ChatUser.objects.get(chat=chat, user=request.user)
    except ChatUser.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Вы не состоите в этом чате'
        }, status=400)
    
    if chat.type == Chat.Type.GROUP and chat_user.role == ChatUser.Role.ADMIN:
        admin_count = ChatUser.objects.filter(chat=chat, role=ChatUser.Role.ADMIN).count()
        if admin_count <= 1:
            return Response({
                'status': 'not ok',
                'error': 'Вы последний администратор. Сначала назначьте другого администратора или удалите чат.'
            }, status=400)
    
    if chat.type == Chat.Type.CHANNEL and chat_user.role == ChatUser.Role.ADMIN:
        admin_count = ChatUser.objects.filter(chat=chat, role=ChatUser.Role.ADMIN).count()
        if admin_count <= 1:
            return Response({
                'status': 'not ok',
                'error': 'Вы последний администратор канала. Сначала назначьте другого администратора или удалите канал.'
            }, status=400)
    
    chat_user.delete()
    
    channel_layer = get_channel_layer()
    
    async_to_sync(channel_layer.group_send)(
        f'user_{request.user.id}',
        {
            'type': 'chat_deleted',
            'chat_uuid': str(chat.uuid)
        }
    )
    
    return Response({
        'status': 'ok',
        'message': 'Вы покинули чат'
    })
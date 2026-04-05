import os
import time
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from tokens.decorators import token_required
from chats.models import Chat
from .models import Message, MessageFile


def get_file_type(filename):
    ext = filename.split('.')[-1].lower()
    image_extensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg']
    return 'img' if ext in image_extensions else 'oth'


@api_view(['POST'])
@token_required
def send_message(request, chat_uuid):
    
    
    try:
        chat = Chat.objects.get(uuid=chat_uuid)
    except Chat.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Чат не найден'})
    
    if not chat.members.filter(user=request.user).exists():
        return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    text = request.data.get('text', '').strip()
    file = request.FILES.get('file')
    
    answer_to_raw = request.data.get('answer_to')
    reply_to_raw = request.data.get('reply_to')
    
    answer_to = None
    reply_to = None
    
    if answer_to_raw and answer_to_raw != '0' and answer_to_raw != 0:
        try:
            answer_to = int(answer_to_raw)
        except (ValueError, TypeError):
            pass
    
    if reply_to_raw and reply_to_raw != '0' and reply_to_raw != 0:
        try:
            reply_to = int(reply_to_raw)
        except (ValueError, TypeError):
            pass
    
    if not text and not file:
        return Response({'status': 'not ok', 'error': 'Нет текста или файла'})
    
    if answer_to:
        try:
            original = Message.objects.get(id=answer_to, chat=chat)
        except Message.DoesNotExist:
            return Response({'status': 'not ok', 'error': 'Сообщение для ответа не найдено'})
    
    if reply_to:
        try:
            original = Message.objects.get(id=reply_to, chat=chat)
        except Message.DoesNotExist:
            return Response({'status': 'not ok', 'error': 'Сообщение для пересылки не найдено'})
    
    with transaction.atomic():
        if file:
            file_type = get_file_type(file.name)
            ext = file.name.split('.')[-1]
            filename = f"messages/{chat.uuid}/{int(time.time())}_{request.user.login}.{ext}"
            path = default_storage.save(filename, ContentFile(file.read()))
            
            message = Message.objects.create(
                chat=chat,
                user=request.user,
                text=None,
                type='file',
                answer_to=answer_to,
                reply_to=reply_to
            )
            
            MessageFile.objects.create(
                message=message,
                path=path,
                type=file_type,
                file_name=file.name,
                file_size=file.size
            )
        else:
            message = Message.objects.create(
                chat=chat,
                user=request.user,
                text=text,
                type='text',
                answer_to=answer_to,
                reply_to=reply_to
            )
        
        chat.last_message_id = message.id
        chat.save()
    
    return Response({
        'status': 'ok',
        'message': 'Сообщение отправлено',
        'message_id': message.id
    })


@api_view(['GET'])
@token_required
def get_message(request, message_id):
    try:
        message = Message.objects.select_related('user').prefetch_related('files').get(id=message_id)
    except Message.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Сообщение не найдено'})
    
    if not message.chat.members.filter(user=request.user).exists():
        return Response({'status': 'not ok', 'error': 'Нет доступа'})
    
    msg_data = {
        'id': message.id,
        'user_login': message.user.login if message.user else None,
        'user_full_name': message.user.full_name if message.user else None,
        'type': message.type,
        'text': message.text,
        'created_at': message.created_at.isoformat(),
        'answer_to': message.answer_to,
        'reply_to': message.reply_to,
        'chat_uuid': str(message.chat.uuid),
        'chat_name': message.chat.name,
        'chat_type': message.chat.type
    }
    
    if message.type == 'file':
        file = message.files.first()
        if file:
            msg_data['file'] = {
                'id': file.id,
                'path': file.path,
                'file_name': file.file_name,
                'file_size': file.file_size,
                'type': file.type
            }
    
    return Response({
        'status': 'ok',
        'message': msg_data,
        'chat_type': message.chat.type,
        'chat_name': message.chat.name
    })


@api_view(['PUT'])
@token_required
def edit_message(request, message_id):
    try:
        message = Message.objects.get(id=message_id)
    except Message.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Сообщение не найдено'})
    
    if message.user != request.user:
        return Response({'status': 'not ok', 'error': 'Можно редактировать только свои сообщения'})
    
    if message.type != 'text':
        return Response({'status': 'not ok', 'error': 'Файлы нельзя редактировать'})
    
    new_text = request.data.get('text', '').strip()
    if not new_text:
        return Response({'status': 'not ok', 'error': 'Текст не может быть пустым'})
    
    message.text = new_text
    message.save()
    
    return Response({
        'status': 'ok',
        'message': 'Сообщение обновлено',
        'message_id': message.id,
        'text': message.text
    })


@api_view(['DELETE'])
@token_required
def delete_message(request, message_id):
    try:
        message = Message.objects.get(id=message_id)
    except Message.DoesNotExist:
        return Response({'status': 'not ok', 'error': 'Сообщение не найдено'})
    
    if message.user != request.user:
        return Response({'status': 'not ok', 'error': 'Можно удалять только свои сообщения'})
    
    if message.type == 'file':
        file_obj = message.files.first()
        if file_obj:
            file_path = os.path.join(settings.MEDIA_ROOT, file_obj.path)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    pass
    
    message.delete()
    
    return Response({
        'status': 'ok',
        'message': 'Сообщение удалено'
    })
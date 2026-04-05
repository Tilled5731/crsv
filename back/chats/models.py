import uuid
from django.db import models
from users.models import User


class Chat(models.Model):
    class Type(models.TextChoices):
        PERSONAL = 'p', 'Personal'
        GROUP = 'g', 'Group'
        CHANNEL = 'c', 'Channel'

    id = models.BigAutoField(primary_key=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    type = models.CharField(
        max_length=1,
        choices=Type.choices,
        null=False
    )
    name = models.CharField(max_length=50, null=True, blank=True)
    image = models.CharField(max_length=200, null=True, blank=True)
    last_message = models.ForeignKey(
        'messages.Message',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        db_column='last_message_id'
    )
    
    class Meta:
        db_table = 'chats'


class ChatUser(models.Model):
    class Role(models.TextChoices):
        MEMBER = 'm', 'Member'
        ADMIN = 'a', 'Admin'

    id = models.BigAutoField(primary_key=True)
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        db_column='chat_id',
        related_name='members'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='chats'
    )
    role = models.CharField(
        max_length=1,
        choices=Role.choices,
        default=Role.MEMBER,
        null=False
    )
    last_message_read = models.BigIntegerField(null=True, blank=True)
    
    class Meta:
        db_table = 'chat_users'
        unique_together = ['chat', 'user']
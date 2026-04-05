from django.db import models
from users.models import User
from chats.models import Chat

class Message(models.Model):
    class Type(models.TextChoices):
        TEXT = 'text', 'Text'
        FILE = 'file', 'File'

    id = models.BigAutoField(primary_key=True)
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        db_column='chat_id',
        related_name='messages'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='user_id',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    text = models.CharField(max_length=4096, null=True, blank=True)
    type = models.CharField(
        max_length=5,
        choices=Type.choices,
        default=Type.TEXT,
        null=False
    )
    answer_to = models.BigIntegerField(null=True, blank=True, default=None)
    reply_to = models.BigIntegerField(null=True, blank=True, default=None)
    
    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
    
    def __str__(self):
        if self.type == self.Type.TEXT:
            return f"Message {self.id}: {self.text[:50]}"
        return f"Message {self.id}: [FILE]"


class MessageFile(models.Model):
    class Type(models.TextChoices):
        IMAGE = 'img', 'Image'
        OTHER = 'oth', 'Other'

    id = models.BigAutoField(primary_key=True)
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        db_column='message_id',
        related_name='files'
    )
    path = models.CharField(max_length=200, null=False)
    type = models.CharField(max_length=3, choices=Type.choices, null=False)
    file_name = models.CharField(max_length=200, null=False)
    file_size = models.PositiveBigIntegerField(null=False)
    
    class Meta:
        db_table = 'message_files'
    
    def __str__(self):
        return f"File {self.file_name} for message {self.message_id}"
from django.db import models
from users.models import User

class UserToken(models.Model):
    user_id = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='user_id'
    )
    token = models.CharField(max_length=100, unique=True, null=True)
    end_date = models.DateTimeField(null=True)
    
    class Meta:
        db_table = 'user_tokens'
from django.db import models

class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    login = models.CharField(max_length=20, unique=True, null=False)
    password = models.CharField(max_length=200, null=False)
    full_name = models.CharField(max_length=50, default='Пользователь', null=False)
    description = models.CharField(max_length=200, null=False)
    image = models.CharField(max_length=200, null=True)
    
    class Meta:
        db_table = 'users'
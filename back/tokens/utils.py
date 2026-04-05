import secrets
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

def generate_token():
    return secrets.token_hex(32)

def get_token_end_date():
    return timezone.now() + timedelta(days=settings.TOKEN_MAX_AGE_DAYS)
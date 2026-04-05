import re

def validate_login(login):
    pattern = r'^[a-zA-Z0-9_]+$'
    if not re.match(pattern, login):
        return False, "Логин может содержать только латинские буквы, цифры и нижнее подчеркивание"
    return True, ""

def validate_password(password):
    if len(password) < 8:
        return False, "Пароль должен содержать минимум 8 символов"
    
    if not re.match(r'^[a-zA-Z0-9!@#$%^&*()_+\-=[\]{};:,.<>?]+$', password):
        return False, "Пароль может содержать только латинские буквы, цифры и спецсимволы"
    
    if not re.search(r'[A-Z]', password):
        return False, "Пароль должен содержать хотя бы одну заглавную букву"
    
    if not re.search(r'[0-9]', password):
        return False, "Пароль должен содержать хотя бы одну цифру"
    
    return True, ""
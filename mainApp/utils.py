import functools
from rest_framework_simplejwt.tokens import RefreshToken
from .GlobalResponse import DefualtResponse

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def try_except():
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception:
                return DefualtResponse()  
                
        return wrapper
    return decorator
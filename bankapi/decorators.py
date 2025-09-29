from functools import wraps
from rest_framework.response import Response

def require_session_user_match(func):
    @wraps(func)
    def wrapper(self, request, user_id, *args, **kwargs):
        session_user_id = request.session.get('logged_in_user_id')
        if session_user_id != user_id:
            return Response({
                "error": "Unauthorized access. Please login as the correct user to access this data."
            }, status=403)
        return func(self, request, user_id, *args, **kwargs)
    return wrapper

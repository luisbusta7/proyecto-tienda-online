from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def administrador_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.es_administrador:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    
    return _wrapped
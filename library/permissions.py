from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*codes):
    """Көрініске тек көрсетілген рөлдегі пайдаланушыларды жібереді.

    Әкімші кітапханашының барлық құқығына ие болғандықтан, «librarian»
    рөлін талап ететін беттер оған да ашық.
    """
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            code = request.user.role_code
            allowed = set(codes) | ({"admin"} if "librarian" in codes else set())
            if code not in allowed:
                raise PermissionDenied("Бұл бетке кіруге құқығыңыз жоқ.")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator

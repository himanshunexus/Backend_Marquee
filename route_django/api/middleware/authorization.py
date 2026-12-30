from functools import wraps

from django.http import JsonResponse


def require_role(required_role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            role = request.headers.get("x-role")
            if role != required_role:
                return JsonResponse(
                    {"error": f"Forbidden: requires x-role: {required_role}"},
                    status=403,
                )
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator

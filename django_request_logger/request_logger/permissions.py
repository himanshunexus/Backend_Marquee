"""Classroom authentication, role authorization, and ownership decorators."""

from functools import wraps

from django.http import JsonResponse

from .sample_data import POKEMON, USERS


def authenticate(view_func):
    """Identify a sample user from the ``user-id`` request header."""

    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        user_id = request.headers.get("user-id")
        if not user_id:
            return JsonResponse({"error": "Missing user-id header"}, status=401)

        user = next((item for item in USERS if str(item["id"]) == user_id), None)
        if user is None:
            return JsonResponse({"error": "User not found"}, status=401)

        request.user = user
        return view_func(request, *args, **kwargs)

    return wrapped


def authorize(*allowed_roles):
    """Return a view decorator that permits only the supplied roles."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            user = getattr(request, "user", None)
            if user is None or user.get("role") not in allowed_roles:
                return JsonResponse({"error": "Forbidden"}, status=403)
            return view_func(request, *args, **kwargs)

        return wrapped

    return decorator


def checkOwnership(view_func):
    """Find the Pokémon and permit admins or its owning trainer."""

    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        pokemon_id = kwargs.get("pokemon_id")
        pokemon = next((item for item in POKEMON if item["id"] == pokemon_id), None)
        if pokemon is None:
            return JsonResponse({"error": "Pokémon not found"}, status=404)

        user = getattr(request, "user", None)
        if user is None:
            return JsonResponse({"error": "Unauthorized"}, status=401)
        role = user["role"]
        can_update = (
            role == "admin"
            or (role == "trainer" and pokemon["ownerId"] == user["id"])
            or (role == "supervisor" and pokemon["power"] < 50)
        )
        if not can_update:
            return JsonResponse({"error": "You cannot update this Pokémon"}, status=403)

        request.pokemon = pokemon
        return view_func(request, *args, **kwargs)

    return wrapped

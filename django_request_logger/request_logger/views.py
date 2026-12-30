import json

from django.http import HttpResponseNotAllowed, JsonResponse

from .permissions import authenticate, authorize, checkOwnership
from .sample_data import POKEMON


def home(request):
    return JsonResponse({"message": "Django request logger is running"})


@authenticate
def pokemon_collection(request):
    if request.method == "GET":
        if request.user["role"] not in ("admin", "trainer", "viewer", "supervisor"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        return JsonResponse({"pokemon": POKEMON})

    if request.method == "POST":
        if request.user["role"] not in ("admin", "trainer"):
            return JsonResponse({"error": "Forbidden"}, status=403)
        return create_pokemon(request)

    return HttpResponseNotAllowed(["GET", "POST"])


def read_json_body(request):
    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"error": "Request body must be valid JSON"}, status=400)
    if not isinstance(payload, dict):
        return None, JsonResponse({"error": "Request body must be a JSON object"}, status=400)
    return payload, None


def create_pokemon(request):
    payload, error_response = read_json_body(request)
    if error_response:
        return error_response

    pokemon_id = payload.get("id")
    name = payload.get("name")
    power = payload.get("power")

    if isinstance(pokemon_id, bool) or not isinstance(pokemon_id, int) or pokemon_id <= 0:
        return JsonResponse({"error": "id must be a positive integer"}, status=400)
    if any(pokemon["id"] == pokemon_id for pokemon in POKEMON):
        return JsonResponse({"error": "Pokémon ID already exists"}, status=409)
    if not isinstance(name, str) or not name.strip():
        return JsonResponse({"error": "name must be a non-empty string"}, status=400)
    if isinstance(power, bool) or not isinstance(power, int) or power <= 0:
        return JsonResponse({"error": "power must be a positive integer"}, status=400)

    pokemon = {
        "id": pokemon_id,
        "name": name.strip(),
        "power": power,
        "ownerId": request.user["id"],
    }
    if isinstance(payload.get("type"), str) and payload["type"].strip():
        pokemon["type"] = payload["type"].strip()

    POKEMON.append(pokemon)
    return JsonResponse({"pokemon": pokemon}, status=201)


@authenticate
@authorize("admin")
def admin_dashboard(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])
    return JsonResponse({"message": "Welcome to the admin dashboard"})


@authenticate
@authorize("admin", "trainer", "supervisor")
@checkOwnership
def update_pokemon(request, pokemon_id):
    if request.method not in ("PUT", "PATCH"):
        return HttpResponseNotAllowed(["PUT", "PATCH"])

    payload, error_response = read_json_body(request)
    if error_response:
        return error_response

    # Do not allow clients to change the resource ID or its owner.
    if "name" in payload:
        if not isinstance(payload["name"], str) or not payload["name"].strip():
            return JsonResponse({"error": "name must be a non-empty string"}, status=400)
        request.pokemon["name"] = payload["name"].strip()
    if "type" in payload:
        if not isinstance(payload["type"], str) or not payload["type"].strip():
            return JsonResponse({"error": "type must be a non-empty string"}, status=400)
        request.pokemon["type"] = payload["type"].strip()
    if "power" in payload:
        power = payload["power"]
        if isinstance(power, bool) or not isinstance(power, int) or power <= 0:
            return JsonResponse({"error": "power must be a positive integer"}, status=400)
        request.pokemon["power"] = power

    return JsonResponse({"pokemon": request.pokemon})

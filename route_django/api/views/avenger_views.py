import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from api.data.avengers import avengers
from api.data.missions import missions
from api.middleware.authorization import require_role

@csrf_exempt
def avengers_collection(request):
    if request.method == "GET":
        min_power = request.GET.get("minPower")
        if min_power is not None:
            try:
                min_power = int(min_power)
            except ValueError:
                return JsonResponse({"error": "minPower must be a number"}, status=400)
            result = [a for a in avengers if a["power"] >= min_power]
            return JsonResponse(result, safe=False, status=200)
        return JsonResponse(avengers, safe=False, status=200)

    if request.method == "POST":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        new_id = max((a["id"] for a in avengers), default=0) + 1
        new_avenger = {
            "id": new_id,
            "name": body.get("name"),
            "power": body.get("power", 0),
            "status": body.get("status", "active"),
        }
        if not new_avenger["name"]:
            return JsonResponse({"error": "Name is required"}, status=400)
        avengers.append(new_avenger)
        return JsonResponse(new_avenger, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def active_avengers(request):
    if request.method == "GET":
        result = [a for a in avengers if a["status"] == "active"]
        return JsonResponse(result, safe=False, status=200)
    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def avenger_detail(request, avenger_id):
    avenger = next((a for a in avengers if a["id"] == avenger_id), None)
    if not avenger:
        return JsonResponse({"error": "Avenger not found"}, status=404)

    if request.method == "GET":
        return JsonResponse(avenger, status=200)

    if request.method == "PUT":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        avenger["name"] = body.get("name", "")
        avenger["power"] = body.get("power", 0)
        avenger["status"] = body.get("status", "inactive")
        return JsonResponse(avenger, status=200)

    if request.method == "PATCH":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        for field in ("name", "power", "status"):
            if field in body:
                avenger[field] = body[field]
        return JsonResponse(avenger, status=200)

    if request.method == "DELETE":
        return delete_avenger(request, avenger_id)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@require_role("admin")
def delete_avenger(request, avenger_id):
    global avengers
    avenger = next((a for a in avengers if a["id"] == avenger_id), None)
    if not avenger:
        return JsonResponse({"error": "Avenger not found"}, status=404)
    avengers.remove(avenger)
    return JsonResponse({"message": "Avenger removed", "avenger": avenger}, status=200)


# Bonus Challenge 1: Nested Routing
def avenger_missions(request, avenger_id):
    avenger = next((a for a in avengers if a["id"] == avenger_id), None)
    if not avenger:
        return JsonResponse({"error": "Avenger not found"}, status=404)
    assigned = [m for m in missions if avenger_id in m["assignedAvengers"]]
    return JsonResponse(assigned, safe=False, status=200)
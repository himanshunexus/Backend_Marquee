import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from api.data.missions import missions
from api.data.avengers import avengers
from api.middleware.authorization import require_role

@csrf_exempt
@require_role("shield-agent")
def missions_collection(request):
    if request.method == "GET":
        status = request.GET.get("status")
        if status:
            result = [m for m in missions if m["status"] == status]
            return JsonResponse(result, safe=False, status=200)
        return JsonResponse(missions, safe=False, status=200)

    if request.method == "POST":
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        new_id = max((m["id"] for m in missions), default=100) + 1
        new_mission = {
            "id": new_id,
            "name": body.get("name"),
            "location": body.get("location", "Unknown"),
            "difficulty": body.get("difficulty", "medium"),
            "status": body.get("status", "pending"),
            "assignedAvengers": [],
        }
        missions.append(new_mission)
        return JsonResponse(new_mission, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
@require_role("shield-agent")
def mission_detail(request, mission_id):
    mission = next((m for m in missions if m["id"] == mission_id), None)
    if not mission:
        return JsonResponse({"error": "Mission not found"}, status=404)

    if request.method == "GET":
        return JsonResponse(mission, status=200)

    if request.method == "DELETE":
        missions.remove(mission)
        return JsonResponse({"message": "Mission deleted", "mission": mission}, status=200)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
@require_role("shield-agent")
def update_mission_status(request, mission_id):
    if request.method != "PATCH":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    mission = next((m for m in missions if m["id"] == mission_id), None)
    if not mission:
        return JsonResponse({"error": "Mission not found"}, status=404)
    body = json.loads(request.body)
    mission["status"] = body.get("status", mission["status"])
    return JsonResponse(mission, status=200)


@csrf_exempt
@require_role("shield-agent")
def assign_avenger(request, mission_id):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    mission = next((m for m in missions if m["id"] == mission_id), None)
    if not mission:
        return JsonResponse({"error": "Mission not found"}, status=404)

    body = json.loads(request.body)
    avenger_id = body.get("avengerId")
    avenger = next((a for a in avengers if a["id"] == avenger_id), None)

    if not avenger:
        return JsonResponse({"error": "Avenger not found"}, status=404)
    if avenger["status"] != "active":
        return JsonResponse({"error": "Avenger is not active"}, status=400)
    if mission["status"] == "completed":
        return JsonResponse({"error": "Mission is already completed"}, status=400)
    if avenger_id in mission["assignedAvengers"]:
        return JsonResponse({"error": "Avenger already assigned to this mission"}, status=409)

    mission["assignedAvengers"].append(avenger_id)
    return JsonResponse(mission, status=200)
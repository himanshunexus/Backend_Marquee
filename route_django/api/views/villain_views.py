import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from api.data.villains import villains
from api.middleware.authorization import require_role

@csrf_exempt
def villains_collection(request):
    if request.method == "GET":
        min_threat = request.GET.get("minThreat")
        if min_threat is not None:
            result = [v for v in villains if v["threatLevel"] >= int(min_threat)]
            return JsonResponse(result, safe=False, status=200)
        return JsonResponse(villains, safe=False, status=200)

    if request.method == "POST":
        body = json.loads(request.body)
        new_id = max((v["id"] for v in villains), default=200) + 1
        new_villain = {
            "id": new_id,
            "name": body.get("name"),
            "threatLevel": body.get("threatLevel", 50),
            "captured": body.get("captured", False),
        }
        villains.append(new_villain)
        
        return JsonResponse(new_villain, status=201)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def wanted_villains(request):
    result = [v for v in villains if not v["captured"]]
    return JsonResponse(result, safe=False, status=200)


@csrf_exempt
def villain_detail(request, villain_id):
    villain = next((v for v in villains if v["id"] == villain_id), None)
    if not villain:
        return JsonResponse({"error": "Villain not found"}, status=404)

    if request.method == "GET":
        return JsonResponse(villain, status=200)
    if request.method == "DELETE":
        return delete_villain(request, villain_id)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@csrf_exempt
def capture_villain(request, villain_id):
    if request.method != "PATCH":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    villain = next((v for v in villains if v["id"] == villain_id), None)
    if not villain:
        return JsonResponse({"error": "Villain not found"}, status=404)
    villain["captured"] = True
    return JsonResponse(villain, status=200)


@require_role("admin")
def delete_villain(request, villain_id):
    villain = next((v for v in villains if v["id"] == villain_id), None)
    if not villain:
        return JsonResponse({"error": "Villain not found"}, status=404)
    villains.remove(villain)
    return JsonResponse({"message": "Villain removed", "villain": villain}, status=200)
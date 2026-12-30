from django.http import JsonResponse
from api.data.avengers import avengers
from api.data.missions import missions
from api.data.villains import villains

def dashboard_summary(request):
    return JsonResponse({
        "totalAvengers": len(avengers),
        "activeAvengers": sum(1 for a in avengers if a["status"] == "active"),
        "inactiveAvengers": sum(1 for a in avengers if a["status"] == "inactive"),
        "totalMissions": len(missions),
        "completedMissions": sum(1 for m in missions if m["status"] == "completed"),
        "ongoingMissions": sum(1 for m in missions if m["status"] == "ongoing"),
        "pendingMissions": sum(1 for m in missions if m["status"] == "pending"),
        "totalVillains": len(villains),
        "capturedVillains": sum(1 for v in villains if v["captured"]),
        "wantedVillains": sum(1 for v in villains if not v["captured"]),
    }, status=200)
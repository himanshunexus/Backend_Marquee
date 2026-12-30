from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def custom_404(request, exception=None):
    return JsonResponse({"error": "Endpoint not found"}, status=404)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/avengers/", include("api.urls.avenger_urls")),
    path("api/missions/", include("api.urls.mission_urls")),
    path("api/villains/", include("api.urls.villain_urls")),
    path("api/dashboard/", include("api.urls.dashboard_urls")),
]

handler404 = custom_404
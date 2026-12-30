from django.urls import path
from api.views import mission_views

urlpatterns = [
    path("", mission_views.missions_collection),
    path("<int:mission_id>", mission_views.mission_detail),
    path("<int:mission_id>/status", mission_views.update_mission_status),
    path("<int:mission_id>/assign", mission_views.assign_avenger),
]
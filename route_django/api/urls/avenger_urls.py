from django.urls import path
from api.views import avenger_views

urlpatterns = [
    path("", avenger_views.avengers_collection),
    path("active", avenger_views.active_avengers),  # Static route before dynamic ID
    path("<int:avenger_id>", avenger_views.avenger_detail),
    path("<int:avenger_id>/missions", avenger_views.avenger_missions),
]
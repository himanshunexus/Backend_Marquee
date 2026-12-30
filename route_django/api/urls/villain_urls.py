from django.urls import path
from api.views import villain_views

urlpatterns = [
    path("", villain_views.villains_collection),
    path("wanted", villain_views.wanted_villains),  # Static route before dynamic ID
    path("<int:villain_id>", villain_views.villain_detail),
    path("<int:villain_id>/capture", villain_views.capture_villain),
]
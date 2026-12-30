from django.urls import path
from api.views import dashboard_views

urlpatterns = [
    path("", dashboard_views.dashboard_summary),
]
from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("calc/", views.calculator, name="calculator"),
    path("add/", views.add, name="add"),
    path("sub/", views.sub, name="sub"),
    path("mul/", views.mul, name="mul"),
    path("div/", views.div, name="div"),
    path("items/<int:item_id>/", views.item_detail, name="item-detail"),
    path("events/", views.sse_events, name="sse-events"),
    path("echo/", views.echo, name="echo"),
    path("status/", views.index, name="index"),
]
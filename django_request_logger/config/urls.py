from django.urls import path

from request_logger.views import admin_dashboard, home, pokemon_collection, update_pokemon

urlpatterns = [
    path("", home, name="home"),
    path("pokemon", pokemon_collection, name="pokemon-collection"),
    path("pokemon/", pokemon_collection, name="pokemon-collection-slash"),
    path("pokemon/<int:pokemon_id>/", update_pokemon, name="pokemon-update"),
    path("admin-dashboard/", admin_dashboard, name="admin-dashboard"),
]

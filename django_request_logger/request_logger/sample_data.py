"""In-memory classroom data for the simulated authentication example."""

USERS = [
    {"id": 1, "name": "Ash", "role": "admin"},
    {"id": 2, "name": "Misty", "role": "trainer"},
    {"id": 3, "name": "Brock", "role": "trainer"},
    {"id": 4, "name": "Tracey", "role": "viewer"},
    {"id": 5, "name": "Professor Oak", "role": "supervisor"},
]

POKEMON = [
    {"id": 1, "name": "Pikachu", "type": "Electric", "power": 55, "ownerId": 2},
    {"id": 2, "name": "Onix", "type": "Rock/Ground", "power": 45, "ownerId": 3},
    {"id": 3, "name": "Starmie", "type": "Water/Psychic", "power": 60, "ownerId": 2},
]

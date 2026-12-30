# Django request logger

A small Django project with Django equivalents for common Express middleware:

- **Helmet:** Django's built-in `SecurityMiddleware` and security settings.
- **Morgan:** request method, full URL, status, and timestamp logged to the terminal.
- **Rate limiting:** 60 requests per client IP per minute, returning HTTP 429 when exceeded.
- **CORS:** `django-cors-headers`, closed by default until an origin is added to settings.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The response is a small JSON message; the request details appear in the terminal running Django.

To allow a frontend running on another origin, set `CORS_ALLOWED_ORIGINS` in `config/settings.py`, for example:

```python
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
```

The rate limiter uses in-memory storage for this small single-process demo. Use a shared cache such as Redis for multi-process or production deployments. HTTPS redirect and HSTS are off for local development; enable them only when the app is served over HTTPS.

## User roles and Pokémon permissions

Protected endpoints use classroom-only simulated authentication. Send a `user-id` header with each request:

| ID | User | Role |
| --- | --- | --- |
| 1 | Ash | admin |
| 2 | Misty | trainer |
| 3 | Brock | trainer |
| 4 | Tracey | viewer |
| 5 | Professor Oak | supervisor |

- `GET /pokemon` — admin, trainer, viewer, or supervisor can view Pokémon.
- `POST /pokemon` — admin or trainer can create Pokémon. Send a unique positive integer `id`, a non-empty `name`, and a positive integer `power`. `ownerId` is always set from the authenticated user; any submitted `ownerId` is ignored.
- `GET /admin-dashboard/` — admin only.
- `PATCH /pokemon/<id>/` — admins can update any Pokémon; trainers can update their own; supervisors can update any Pokémon whose current power is below 50. The JSON body can update `name`, `type`, and/or `power`.

Example: Misty owns Pikachu (ID 1), so this succeeds:

```bash
curl -X PATCH http://127.0.0.1:8000/pokemon/1/ \
  -H 'user-id: 2' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Pikachu Plus"}'
```

If Misty tries to update Onix (ID 2), which belongs to Brock, the endpoint returns 403. Use `user-id: 1` to try the admin override. Missing or unknown user IDs return 401, and unknown Pokémon IDs return 404. These users and Pokémon are stored in memory, so updates reset when the server restarts. Header-based authentication is only for classroom practice, not production use.

Create a Pokémon as Misty. The request's `ownerId`, if included, is ignored:

```bash
curl -X POST http://127.0.0.1:8000/pokemon \
  -H 'user-id: 2' \
  -H 'Content-Type: application/json' \
  -d '{"id":4,"name":"Psyduck","power":30,"ownerId":3}'
```

Professor Oak (`user-id: 5`) can update Onix because its current power is 45, but cannot update Pikachu while its current power is 55. The admin dashboard still permits only the admin role.

Example log line:

```text
"GET /?demo=1" status=200 timestamp=2026-12-29T10:00:00+00:00
```

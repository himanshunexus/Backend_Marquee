# Hogwarts Student Management API (Django)

Simple Django REST-style API (no external database, in-memory list) for the Hogwarts Student Management assignment.

## Setup

```bash
cd /Users/mahi../Desktop/Practice/APIone
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 3000
```

Server runs on: `http://127.0.0.1:3000`

## Endpoints

### GET
- `GET /students` - list all students
- `GET /students/<id>` - get student by ID
- `GET /students?house=Gryffindor` - filter by house (case-insensitive)
- `GET /students?minPower=85` - magicPower >= 85
- `GET /students?maxPower=95` - magicPower <= 95 (bonus)
- `GET /students?status=Active` - filter by status
- `GET /students?search=harry` - search by name (case-insensitive)
- `GET /students?minPower=80&maxPower=95` - power range (bonus)
- `GET /students?house=Gryffindor&status=Active` - multiple filters (bonus)
- `GET /students?sort=magicPower&order=desc` - sort (bonus)
- `GET /students/top-wizard` - highest magic power
- `GET /students/weakest-wizard` - lowest magic power (bonus)
- `GET /students/count` - total students
- `GET /students/house-stats` - students per house (bonus)
- `GET /students/average-power` - average magic power (bonus)

### POST
- `POST /students`
```json
{
  "id": 8,
  "name": "Ginny Weasley",
  "house": "Gryffindor",
  "year": 4,
  "magicPower": 89,
  "status": "Active"
}
```

### PUT (full replacement, preserves ID)
- `PUT /students/3`
```json
{
  "name": "Ronald Weasley",
  "house": "Gryffindor",
  "year": 6,
  "magicPower": 90,
  "status": "Active"
}
```

### PATCH (partial update)
- `PATCH /students/1` (increase power)
```json
{ "magicPower": 99 }
```
- `PATCH /students/4` (transfer house)
```json
{ "house": "Ravenclaw" }
```
- `PATCH /students/5` (promote year)
```json
{ "year": 5 }
```
- `PATCH /students/3` (suspend)
```json
{ "status": "Suspended" }
```
- `PATCH /students/7` (multiple fields)
```json
{ "magicPower": 92, "year": 6, "status": "Active" }
```

### DELETE
- `DELETE /students/6`

## Notes (matches assignment)
- Data is stored in a Python list in `students/views.py` (same file as logic).
- Duplicate IDs are rejected (`409`).
- Missing student returns `404`.
- Invalid payload returns `400`.
- POST returns `201` on success.
- PUT replaces the full record (all fields required) but preserves the original ID.
- PATCH updates only provided fields and does not allow ID modification.
- Static routes like `/students/top-wizard` are declared before `/students/<id>`.

## Quick Postman test order
1. `GET /students`
2. `GET /students/1`
3. `GET /students?house=gryffindor&status=Active`
4. `POST /students` (Ginny)
5. `PUT /students/3`
6. `PATCH /students/4` (house transfer)
7. `DELETE /students/6`
8. `GET /students/6` (verify 404)
9. `GET /students/top-wizard`
10. `GET /students/house-stats`

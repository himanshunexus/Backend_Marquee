import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Initial dataset (kept in the same file as required)
students = [
    {"id": 1, "name": "Harry Potter", "house": "Gryffindor", "year": 5, "magicPower": 95, "status": "Active"},
    {"id": 2, "name": "Hermione Granger", "house": "Gryffindor", "year": 5, "magicPower": 98, "status": "Active"},
    {"id": 3, "name": "Ron Weasley", "house": "Gryffindor", "year": 5, "magicPower": 80, "status": "Active"},
    {"id": 4, "name": "Draco Malfoy", "house": "Slytherin", "year": 5, "magicPower": 88, "status": "Active"},
    {"id": 5, "name": "Luna Lovegood", "house": "Ravenclaw", "year": 4, "magicPower": 85, "status": "Active"},
    {"id": 6, "name": "Cedric Diggory", "house": "Hufflepuff", "year": 7, "magicPower": 92, "status": "Inactive"},
    {"id": 7, "name": "Neville Longbottom", "house": "Gryffindor", "year": 5, "magicPower": 75, "status": "Active"},
]

REQUIRED_FIELDS = ["id", "name", "house", "year", "magicPower", "status"]
UPDATABLE_FIELDS = ["name", "house", "year", "magicPower", "status"]


def parse_body(request):
    """Parse JSON request body."""
    if not request.body:
        return None, "Request body is required."
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, "Invalid JSON body."
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."
    return data, None


def find_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return student
    return None


def validate_student_payload(data, require_id=True):
    """Validate full student payload for POST/PUT."""
    required = REQUIRED_FIELDS if require_id else [f for f in REQUIRED_FIELDS if f != "id"]
    missing = [field for field in required if field not in data]
    if missing:
        return f"Missing required fields: {', '.join(missing)}"

    # Basic type checks (simple and strict enough for assignment)
    if require_id:
        if not isinstance(data["id"], int) or data["id"] <= 0:
            return "Field 'id' must be a positive integer."
    if not isinstance(data["name"], str) or not data["name"].strip():
        return "Field 'name' must be a non-empty string."
    if not isinstance(data["house"], str) or not data["house"].strip():
        return "Field 'house' must be a non-empty string."
    if not isinstance(data["year"], int):
        return "Field 'year' must be an integer."
    if not isinstance(data["magicPower"], int):
        return "Field 'magicPower' must be an integer."
    if not isinstance(data["status"], str) or not data["status"].strip():
        return "Field 'status' must be a non-empty string."
    return None


@csrf_exempt
def students_collection(request):
    # GET /students (with filters/search/sort)
    if request.method == "GET":
        result = list(students)

        # Filter by house (case-insensitive)
        house = request.GET.get("house")
        if house:
            result = [s for s in result if s["house"].lower() == house.lower()]

        # Filter by status (case-insensitive for convenience)
        status = request.GET.get("status")
        if status:
            result = [s for s in result if s["status"].lower() == status.lower()]

        # Search by name (case-insensitive)
        search = request.GET.get("search")
        if search:
            result = [s for s in result if search.lower() in s["name"].lower()]

        # Filter by minPower / maxPower
        min_power = request.GET.get("minPower")
        max_power = request.GET.get("maxPower")
        if min_power is not None:
            try:
                min_power_val = int(min_power)
            except ValueError:
                return JsonResponse({"error": "minPower must be an integer."}, status=400)
            result = [s for s in result if s["magicPower"] >= min_power_val]

        if max_power is not None:
            try:
                max_power_val = int(max_power)
            except ValueError:
                return JsonResponse({"error": "maxPower must be an integer."}, status=400)
            result = [s for s in result if s["magicPower"] <= max_power_val]

        # Sorting (bonus): ?sort=magicPower&order=desc
        sort_by = request.GET.get("sort")
        order = request.GET.get("order", "asc").lower()
        if sort_by:
            if sort_by not in ["id", "name", "house", "year", "magicPower", "status"]:
                return JsonResponse({"error": "Invalid sort field."}, status=400)
            if order not in ["asc", "desc"]:
                return JsonResponse({"error": "order must be 'asc' or 'desc'."}, status=400)
            result = sorted(result, key=lambda s: s[sort_by], reverse=(order == "desc"))

        return JsonResponse({"count": len(result), "students": result}, status=200)

    # POST /students
    if request.method == "POST":
        data, error = parse_body(request)
        if error:
            return JsonResponse({"error": error}, status=400)

        validation_error = validate_student_payload(data, require_id=True)
        if validation_error:
            return JsonResponse({"error": validation_error}, status=400)

        # Prevent duplicate IDs
        if any(s["id"] == data["id"] for s in students):
            return JsonResponse({"error": f"Student with id {data['id']} already exists."}, status=409)

        new_student = {
            "id": data["id"],
            "name": data["name"].strip(),
            "house": data["house"].strip(),
            "year": data["year"],
            "magicPower": data["magicPower"],
            "status": data["status"].strip(),
        }
        students.append(new_student)
        return JsonResponse(
            {"message": "Student registered successfully.", "student": new_student},
            status=201,
        )

    return JsonResponse({"error": "Method not allowed."}, status=405)


@csrf_exempt
def student_detail(request, student_id):
    student = find_student(student_id)

    # GET /students/:id
    if request.method == "GET":
        if not student:
            return JsonResponse({"error": f"Student with id {student_id} not found."}, status=404)
        return JsonResponse({"student": student}, status=200)

    # PUT /students/:id (complete replacement, preserve ID)
    if request.method == "PUT":
        if not student:
            return JsonResponse({"error": f"Student with id {student_id} not found."}, status=404)

        data, error = parse_body(request)
        if error:
            return JsonResponse({"error": error}, status=400)

        # Ensure all required fields are provided (id may be omitted; we preserve original)
        required_for_put = ["name", "house", "year", "magicPower", "status"]
        missing = [field for field in required_for_put if field not in data]
        if missing:
            return JsonResponse({"error": f"Missing required fields: {', '.join(missing)}"}, status=400)

        # If client sends id, it must match the route id (or we ignore but do not allow change)
        if "id" in data and data["id"] != student_id:
            return JsonResponse({"error": "Student ID cannot be modified."}, status=400)

        validation_error = validate_student_payload({**data, "id": student_id}, require_id=True)
        if validation_error:
            return JsonResponse({"error": validation_error}, status=400)

        # Replace complete record but preserve original ID
        student.clear()
        student.update({
            "id": student_id,
            "name": data["name"].strip(),
            "house": data["house"].strip(),
            "year": data["year"],
            "magicPower": data["magicPower"],
            "status": data["status"].strip(),
        })
        return JsonResponse({"message": "Student updated successfully.", "student": student}, status=200)

    # PATCH /students/:id (partial update)
    if request.method == "PATCH":
        if not student:
            return JsonResponse({"error": f"Student with id {student_id} not found."}, status=404)

        data, error = parse_body(request)
        if error:
            return JsonResponse({"error": error}, status=400)

        if not data:
            return JsonResponse({"error": "At least one field must be provided for update."}, status=400)

        # Prevent ID modification
        if "id" in data and data["id"] != student_id:
            return JsonResponse({"error": "Student ID cannot be modified."}, status=400)

        # Only allow known updatable fields
        unknown_fields = [k for k in data.keys() if k not in UPDATABLE_FIELDS and k != "id"]
        if unknown_fields:
            return JsonResponse({"error": f"Unknown/unsupported fields: {', '.join(unknown_fields)}"}, status=400)

        # Validate provided fields
        if "name" in data:
            if not isinstance(data["name"], str) or not data["name"].strip():
                return JsonResponse({"error": "Field 'name' must be a non-empty string."}, status=400)
            student["name"] = data["name"].strip()
        if "house" in data:
            if not isinstance(data["house"], str) or not data["house"].strip():
                return JsonResponse({"error": "Field 'house' must be a non-empty string."}, status=400)
            student["house"] = data["house"].strip()
        if "year" in data:
            if not isinstance(data["year"], int):
                return JsonResponse({"error": "Field 'year' must be an integer."}, status=400)
            student["year"] = data["year"]
        if "magicPower" in data:
            if not isinstance(data["magicPower"], int):
                return JsonResponse({"error": "Field 'magicPower' must be an integer."}, status=400)
            student["magicPower"] = data["magicPower"]
        if "status" in data:
            if not isinstance(data["status"], str) or not data["status"].strip():
                return JsonResponse({"error": "Field 'status' must be a non-empty string."}, status=400)
            student["status"] = data["status"].strip()

        return JsonResponse({"message": "Student updated successfully.", "student": student}, status=200)

    # DELETE /students/:id
    if request.method == "DELETE":
        if not student:
            return JsonResponse({"error": f"Student with id {student_id} not found."}, status=404)
        students.remove(student)
        return JsonResponse(
            {"message": f"Student with id {student_id} deleted successfully.", "deletedStudent": student},
            status=200,
        )

    return JsonResponse({"error": "Method not allowed."}, status=405)


def top_wizard(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)
    if not students:
        return JsonResponse({"error": "No students found."}, status=404)
    top = max(students, key=lambda s: s["magicPower"])
    return JsonResponse({"student": top}, status=200)


def weakest_wizard(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)
    if not students:
        return JsonResponse({"error": "No students found."}, status=404)
    weakest = min(students, key=lambda s: s["magicPower"])
    return JsonResponse({"student": weakest}, status=200)


def students_count(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)
    return JsonResponse({"totalStudents": len(students)}, status=200)


def house_stats(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)
    stats = {}
    for student in students:
        house = student["house"]
        stats[house] = stats.get(house, 0) + 1
    return JsonResponse({"houseStats": stats}, status=200)


def average_power(request):
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)
    if not students:
        return JsonResponse({"error": "No students found."}, status=404)
    avg = sum(s["magicPower"] for s in students) / len(students)
    return JsonResponse({"averageMagicPower": round(avg, 2)}, status=200)

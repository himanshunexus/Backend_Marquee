import json
import math
from decimal import Decimal, DecimalException, InvalidOperation

from django.http import JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods


CALCULATIONS = {
    "add": lambda a, b: a + b,
    "sub": lambda a, b: a - b,
    "mul": lambda a, b: a * b,
    "div": lambda a, b: a / b,
}


def _parse_decimal_params(request):
    values = {}
    for name in ("a", "b"):
        raw_value = request.GET.get(name)
        if raw_value is None:
            return None, JsonResponse(
                {"error": f"Missing required query parameter: {name}"},
                status=400,
            )

        try:
            value = Decimal(raw_value)
        except InvalidOperation:
            return None, JsonResponse(
                {"error": f"Query parameter '{name}' must be a valid number"},
                status=400,
            )

        if not value.is_finite():
            return None, JsonResponse(
                {"error": f"Query parameter '{name}' must be a finite number"},
                status=400,
            )
        values[name] = value

    return values, None


def _json_number(value):
    if value == value.to_integral_value():
        return int(value)

    number = float(value)
    if not math.isfinite(number) or (value != 0 and number == 0):
        raise OverflowError
    return number


def _calculate(request, operation):
    values, error_response = _parse_decimal_params(request)
    if error_response:
        return error_response

    a = values["a"]
    b = values["b"]
    if operation == "div" and b == 0:
        return JsonResponse({"error": "Division by zero is not allowed"}, status=400)

    try:
        result = CALCULATIONS[operation](a, b)
        response_data = {
            "operation": operation,
            "a": _json_number(a),
            "b": _json_number(b),
            "result": _json_number(result),
        }
    except (DecimalException, OverflowError, ValueError):
        return JsonResponse(
            {"error": "The numbers are outside the supported range"},
            status=400,
        )

    return JsonResponse(response_data)


@require_http_methods(["GET"])
def calculator(request):
    return render(request, "core/calculator.html")


@require_http_methods(["GET"]) 
def add(request):
    return _calculate(request, "add")


@require_http_methods(["GET"])
def sub(request):
    return _calculate(request, "sub")


@require_http_methods(["GET"])
def mul(request):
    return _calculate(request, "mul")


@require_http_methods(["GET"])
def div(request):
    return _calculate(request, "div")


@require_http_methods(["GET"])
def home(request):
    return JsonResponse(
        {
            "message": "Django HTTP API is running",
            "detail_example": reverse(
                "core:item-detail",
                kwargs={"item_id": 42},
            ),
            "events_url": reverse("core:sse-events"),
            "echo_url": reverse("core:echo"),
        }
    )


@csrf_exempt
@require_http_methods(["GET", "POST"])
def item_detail(request, item_id: int):
    if request.method == "GET":
        return JsonResponse({"id": item_id, "method": "GET"})

    try:
        payload = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"error": "JSON body must be an object"}, status=400)

    return JsonResponse({"id": item_id, "received": payload}, status=201)


@require_http_methods(["GET"])
def sse_events(request):
    def event_stream():
        yield 'event: connected\ndata: {"status": "connected"}\n\n'

    response = StreamingHttpResponse(
        event_stream(),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


@csrf_exempt
@require_http_methods(["GET", "POST"])
def echo(request):
    if request.method == "GET":
        payload = dict(request.GET.lists())
        payload = {key: values if len(values) > 1 else values[0] for key, values in payload.items()}
        return JsonResponse({"method": "GET", "payload": payload})

    content_type = request.content_type or ""
    if content_type == "application/json":
        try:
            payload = json.loads(request.body or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"error": "Invalid JSON body"}, status=400)
    else:
        payload = request.POST.dict()

    return JsonResponse({"method": "POST", "payload": payload}, status=200)


@require_http_methods(["GET"])
def index(request):
    return JsonResponse(
        {
            "message": "Django HTTP API is running",
            "path": request.path,
            "method": request.method,
        }
    )







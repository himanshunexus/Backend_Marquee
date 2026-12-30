import logging
import time
import uuid
from collections import defaultdict, deque
from threading import Lock

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone


logger = logging.getLogger("request_logger")


class RequestLogMiddleware:
    """Morgan-like request logging, including method, URL, and timestamp."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        timestamp = timezone.now().isoformat()
        response = self.get_response(request)
        logger.info(
            '"%s %s" status=%s timestamp=%s',
            request.method,
            request.get_full_path(),
            response.status_code,
            timestamp,
        )
        return response


class RateLimitMiddleware:
    """Basic per-IP sliding-window limiter for local development."""

    _requests = defaultdict(deque)
    _lock = Lock()

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        now = time.monotonic()
        window = settings.REQUEST_RATE_WINDOW_SECONDS
        limit = settings.REQUEST_RATE_LIMIT
        client_ip = request.META.get("REMOTE_ADDR", "unknown")

        with self._lock:
            timestamps = self._requests[client_ip]
            while timestamps and now - timestamps[0] >= window:
                timestamps.popleft()

            if len(timestamps) >= limit:
                logger.warning("rate limit exceeded ip=%s", client_ip)
                return JsonResponse(
                    {"error": "Too many requests. Please try again later."},
                    status=429,
                    headers={"Retry-After": str(max(1, int(window)))},
                )

            timestamps.append(now)

        return self.get_response(request)



class ExampleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Modify or add request data for downstream middleware and the view
        request.custom_value = "added by middleware"

        response = self.get_response(request)

        # Modify the response returned to the client
        response["X-Processed-By"] = "ExampleMiddleware"

        return response



class RequestLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = str(uuid.uuid4())

        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id

        return response
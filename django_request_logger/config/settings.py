"""Settings for the request logging example."""

SECRET_KEY = "dev-only-change-this-key"
DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "corsheaders",
    "request_logger",
]

MIDDLEWARE = [
    # Similar to Helmet: Django's built-in security headers and HTTPS options.
    "django.middleware.security.SecurityMiddleware",
    # CORS middleware must be near the top, before CommonMiddleware.
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "request_logger.middleware.RequestLogMiddleware",
    "request_logger.middleware.RateLimitMiddleware",
]

# CORS is closed by default. Add frontend origins here, for example:
# CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
CORS_ALLOWED_ORIGINS = []

# Development defaults. Enable SECURE_SSL_REDIRECT and HSTS only behind HTTPS.
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0

# Simple in-memory demo limiter: 60 requests per client IP per minute.
REQUEST_RATE_LIMIT = 60
REQUEST_RATE_WINDOW_SECONDS = 60

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "db.sqlite3",
    }
}

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "loggers": {
        "request_logger": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

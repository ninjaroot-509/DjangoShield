"""Synthetic settings for the local example; do not use in production."""
SECRET_KEY = "example-only-not-a-secret"
DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "example.urls"
INSTALLED_APPS = ["djangoshield"]
MIDDLEWARE = ["djangoshield.middleware.SecurityHeadersMiddleware"]
SECURE_CONTENT_TYPE_NOSNIFF = True

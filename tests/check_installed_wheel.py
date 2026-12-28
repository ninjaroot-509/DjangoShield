"""Exercise the installed wheel from a directory outside the checkout."""
from django.conf import settings

settings.configure(
    SECRET_KEY="synthetic-wheel-test-key",
    ALLOWED_HOSTS=["testserver"],
    ROOT_URLCONF=__name__,
    INSTALLED_APPS=["djangoshield"],
    MIDDLEWARE=["djangoshield.middleware.SecurityHeadersMiddleware"],
    SECURE_CONTENT_TYPE_NOSNIFF=False,
)

import django

django.setup()

from django.core.checks import run_checks
from django.http import HttpResponse
from django.test import Client
from django.urls import path

urlpatterns = [path("", lambda request: HttpResponse("ok"))]

assert Client().get("/")["X-Content-Type-Options"] == "nosniff"
assert "djangoshield.W001" in [check.id for check in run_checks()]

import unittest

from django.conf import settings

if not settings.configured:
    settings.configure(
        SECRET_KEY="synthetic-test-key",
        ROOT_URLCONF=__name__,
        ALLOWED_HOSTS=["testserver"],
        INSTALLED_APPS=["djangoshield"],
        MIDDLEWARE=["djangoshield.middleware.SecurityHeadersMiddleware"],
    )

import django

django.setup()

from django.core.checks import run_checks
from django.http import HttpResponse
from django.test import Client, override_settings
from django.urls import path


def index(request):
    return HttpResponse("ok")


def custom_header(request):
    response = HttpResponse("ok")
    response["X-Content-Type-Options"] = "custom"
    return response


urlpatterns = [path("", index), path("custom/", custom_header)]


class MVPTests(unittest.TestCase):
    def test_response_has_nosniff_header(self):
        self.assertEqual(Client().get("/")["X-Content-Type-Options"], "nosniff")

    def test_existing_header_is_preserved(self):
        self.assertEqual(Client().get("/custom/")["X-Content-Type-Options"], "custom")

    @override_settings(SECURE_CONTENT_TYPE_NOSNIFF=False)
    def test_disabled_setting_is_reported(self):
        self.assertIn("djangoshield.W001", [item.id for item in run_checks()])

    @override_settings(SECURE_CONTENT_TYPE_NOSNIFF=True)
    def test_enabled_setting_has_no_warning(self):
        self.assertNotIn("djangoshield.W001", [item.id for item in run_checks()])

    @override_settings(MIDDLEWARE=[])
    def test_missing_security_middleware_is_reported(self):
        self.assertIn("djangoshield.W002", [item.id for item in run_checks()])

    @override_settings(MIDDLEWARE=["djangoshield.middleware.SecurityHeadersMiddleware"])
    def test_shield_middleware_satisfies_check(self):
        self.assertNotIn("djangoshield.W002", [item.id for item in run_checks()])

    @override_settings(MIDDLEWARE=["django.middleware.security.SecurityMiddleware"])
    def test_django_security_middleware_satisfies_check(self):
        self.assertNotIn("djangoshield.W002", [item.id for item in run_checks()])

    @override_settings(MIDDLEWARE=["django.middleware.common.CommonMiddleware"])
    def test_unrelated_middleware_does_not_satisfy_check(self):
        self.assertIn("djangoshield.W002", [item.id for item in run_checks()])

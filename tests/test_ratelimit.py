import unittest
from unittest.mock import Mock, patch

from django.core.cache import cache
from django.http import HttpResponse
from django.test import RequestFactory, override_settings

from djangoshield.ratelimit import RateLimitMiddleware


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()

    def request(self, middleware, address="192.0.2.1"):
        return middleware(self.factory.get("/", REMOTE_ADDR=address))

    @override_settings(DJANGOSHIELD_RATE_LIMIT={"requests": 2, "window_seconds": 60})
    def test_threshold_expiry_and_client_isolation(self):
        middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
        with patch("djangoshield.ratelimit.time.time", return_value=120):
            self.assertEqual(self.request(middleware).status_code, 200)
            self.assertEqual(self.request(middleware).status_code, 200)
            blocked = self.request(middleware)
            self.assertEqual(blocked.status_code, 429)
            self.assertEqual(blocked["Retry-After"], "60")
            self.assertEqual(self.request(middleware, "192.0.2.2").status_code, 200)
        with patch("djangoshield.ratelimit.time.time", return_value=180):
            self.assertEqual(self.request(middleware).status_code, 200)

    @override_settings(DJANGOSHIELD_RATE_LIMIT=None)
    def test_disabled_by_default(self):
        middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
        for _ in range(3):
            self.assertEqual(self.request(middleware).status_code, 200)

    @override_settings(DJANGOSHIELD_RATE_LIMIT={"requests": 0, "window_seconds": 60})
    def test_invalid_configuration_rejected(self):
        with self.assertRaises(ValueError):
            RateLimitMiddleware(lambda request: HttpResponse("ok"))

    @override_settings(DJANGOSHIELD_RATE_LIMIT={"requests": 2, "window_seconds": 60})
    def test_eviction_between_add_and_increment_fails_closed(self):
        middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
        middleware.cache = Mock()
        middleware.cache.add.return_value = False
        middleware.cache.incr.side_effect = ValueError("key missing")
        response = self.request(middleware)
        self.assertEqual(response.status_code, 503)
        middleware.cache.add.assert_called_once()
        middleware.cache.incr.assert_called_once()

    @override_settings(DJANGOSHIELD_RATE_LIMIT={"requests": 2, "window_seconds": 60})
    def test_existing_counter_uses_atomic_increment_result(self):
        middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
        middleware.cache = Mock()
        middleware.cache.add.return_value = False
        middleware.cache.incr.return_value = 3
        self.assertEqual(self.request(middleware).status_code, 429)
        middleware.cache.incr.assert_called_once()

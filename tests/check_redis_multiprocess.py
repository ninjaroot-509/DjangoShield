"""Optional integration check: point DJANGOSHIELD_TEST_REDIS_SOCKET at a private Redis."""
import multiprocessing
import os
import unittest
import uuid
from unittest.mock import patch

from django.conf import settings

SOCKET = os.environ["DJANGOSHIELD_TEST_REDIS_SOCKET"]
os.environ.setdefault("DJANGOSHIELD_TEST_KEY_PREFIX", "ds-test-" + uuid.uuid4().hex)
settings.configure(
    SECRET_KEY="synthetic-test-key",
    CACHES={"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache",
                         "LOCATION": "unix://" + SOCKET,
                         "KEY_PREFIX": os.environ["DJANGOSHIELD_TEST_KEY_PREFIX"]}},
    DJANGOSHIELD_RATE_LIMIT={"requests": 10, "window_seconds": 3600},
    DEFAULT_CHARSET="utf-8",
)


def exercise(barrier, output):
    from django.http import HttpResponse
    from django.test import RequestFactory
    from djangoshield.ratelimit import RateLimitMiddleware

    middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
    factory = RequestFactory()
    try:
        barrier.wait(timeout=10)
        with patch("djangoshield.ratelimit.time.time", return_value=120):
            statuses = [middleware(factory.get("/", REMOTE_ADDR="192.0.2.1")).status_code
                        for _ in range(5)]
        output.put(statuses)
    except Exception as exc:
        output.put(repr(exc))


class RedisMultiprocessTests(unittest.TestCase):
    def test_shared_atomic_limit_and_client_isolation(self):
        from django.http import HttpResponse
        from django.test import RequestFactory
        from djangoshield.ratelimit import RateLimitMiddleware

        context = multiprocessing.get_context("spawn")
        barrier = context.Barrier(8)
        output = context.Queue()
        workers = [context.Process(target=exercise, args=(barrier, output)) for _ in range(8)]
        try:
            for worker in workers:
                worker.start()
            results = [output.get(timeout=20) for _ in workers]
            for worker in workers:
                worker.join(timeout=5)
                self.assertEqual(worker.exitcode, 0)
            self.assertTrue(all(isinstance(result, list) for result in results), results)
            statuses = [status for result in results for status in result]
            self.assertEqual(statuses.count(200), 10)
            self.assertEqual(statuses.count(429), 30)
            middleware = RateLimitMiddleware(lambda request: HttpResponse("ok"))
            request = RequestFactory().get("/", REMOTE_ADDR="192.0.2.2")
            with patch("djangoshield.ratelimit.time.time", return_value=120):
                self.assertEqual(middleware(request).status_code, 200)
        finally:
            for worker in workers:
                if worker.is_alive():
                    worker.terminate()
                worker.join(timeout=5)
            output.close()


if __name__ == "__main__":
    unittest.main()

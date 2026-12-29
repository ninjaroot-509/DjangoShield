"""Opt-in fixed-window request limiting using Django's cache."""

import hashlib
import math
import time

from django.conf import settings
from django.core.cache import caches
from django.http import HttpResponse


class RateLimitMiddleware:
    """Limit requests per REMOTE_ADDR; disabled unless explicitly configured."""

    def __init__(self, get_response):
        self.get_response = get_response
        config = getattr(settings, "DJANGOSHIELD_RATE_LIMIT", None)
        self.enabled = config is not None
        if not self.enabled:
            return
        self.limit = config["requests"]
        self.period = config["window_seconds"]
        if any(isinstance(value, bool) or not isinstance(value, int) or value <= 0
               for value in (self.limit, self.period)):
            raise ValueError("Rate limit requests and window_seconds must be positive integers")
        self.cache = caches[config.get("cache", "default")]

    def __call__(self, request):
        if not self.enabled:
            return self.get_response(request)
        now = time.time()
        window = math.floor(now / self.period)
        identity = request.META.get("REMOTE_ADDR", "")
        digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        key = f"djangoshield:rate:{self.period}:{window}:{digest}"
        # add and incr must be atomic in the selected cache backend.
        if self.cache.add(key, 1, timeout=self.period + 1):
            count = 1
        else:
            try:
                count = self.cache.incr(key)
            except ValueError:
                # Eviction between add and incr must not silently bypass limiting.
                if self.cache.add(key, 1, timeout=self.period + 1):
                    count = 1
                else:
                    count = self.cache.incr(key)
        if count > self.limit:
            response = HttpResponse("Too Many Requests", status=429)
            response["Retry-After"] = str(max(1, math.ceil((window + 1) * self.period - now)))
            return response
        return self.get_response(request)

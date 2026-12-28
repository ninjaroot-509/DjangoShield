from django.conf import settings
from django.core.checks import Tags, Warning, register


@register(Tags.security)
def check_nosniff_setting(app_configs, **kwargs):
    if not getattr(settings, "SECURE_CONTENT_TYPE_NOSNIFF", True):
        return [Warning(
            "SECURE_CONTENT_TYPE_NOSNIFF is disabled.",
            hint="Enable SECURE_CONTENT_TYPE_NOSNIFF to protect responses outside DjangoShield middleware.",
            id="djangoshield.W001",
        )]
    return []


@register(Tags.security)
def check_header_middleware(app_configs, **kwargs):
    middleware = getattr(settings, "MIDDLEWARE", [])
    if not any(name in middleware for name in (
        "djangoshield.middleware.SecurityHeadersMiddleware",
        "django.middleware.security.SecurityMiddleware",
    )):
        return [Warning(
            "Neither DjangoShield nor Django security middleware is configured.",
            hint="Add a security middleware to MIDDLEWARE to set security headers.",
            id="djangoshield.W002",
        )]
    return []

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

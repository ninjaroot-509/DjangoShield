from django.apps import AppConfig


class DjangoShieldConfig(AppConfig):
    name = "djangoshield"
    verbose_name = "DjangoShield"

    def ready(self):
        from . import checks  # noqa: F401

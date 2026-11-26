from django.apps import AppConfig


class SocialConfig(AppConfig):
    """Configuration de l'application métier du réseau social."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "social"

    def ready(self) -> None:
        """Charge les signaux qui créent automatiquement les profils."""
        import social.signals  # noqa: F401

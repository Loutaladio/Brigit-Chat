"""Variables disponibles sur toutes les pages HTML."""
from django.conf import settings


def brand_context(request):
    """Expose le nom, le slogan et l'URL d'installation PWA."""
    return {
        "brand_name": "Brigi+ Chat",
        "brand_slogan": "L'échec est aussi une bénédiction",
        "brand_logo": f"{settings.STATIC_URL}images/brigit-chat-logo.png",
    }

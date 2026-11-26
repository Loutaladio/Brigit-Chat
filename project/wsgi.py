"""Point d'entrée WSGI pour Gunicorn et les hébergeurs Python."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
application = get_wsgi_application()

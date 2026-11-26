#!/usr/bin/env python
"""Point d'entrée des commandes Django de Brigi+ Chat."""
import os
import sys


def main() -> None:
    """Initialise Django puis délègue la commande au gestionnaire intégré."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:  # pragma: no cover - message d'installation
        raise ImportError("Django n'est pas installé. Lancez : pip install -r requirements.txt") from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

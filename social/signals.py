"""Signaux liés au cycle de vie des utilisateurs."""
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_for_user(sender, instance, created, **kwargs):
    """Crée le profil associé dès qu'un compte est créé."""
    if created:
        Profile.objects.create(user=instance)

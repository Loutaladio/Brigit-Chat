"""Peuple la base SQLite avec les comptes et interactions de soutenance.

Usage : python seed_demo.py
Le script est idempotent : il peut être relancé sans créer de doublons.
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
import django

django.setup()

from django.contrib.auth import get_user_model
from social.models import Conversation, ConversationMember, Like, Message, Post

User = get_user_model()


def upsert_user(username, email, password, is_staff=False, is_superuser=False):
    user, created = User.objects.get_or_create(username=username, defaults={"email": email})
    user.email = email
    user.is_staff = is_staff
    user.is_superuser = is_superuser
    user.set_password(password)
    user.save()
    return user


admin = upsert_user("admin", "admin@brigi.chat", "Admin@Brigi2026!", True, True)
demo = upsert_user("demo", "demo@brigi.chat", "Demo@Brigi2026!" )
avenir = upsert_user("avenir", "avenir@brigi.chat", "Avenir@Brigi2026!")

# Neuf comptes techniques servent à reproduire une publication proche du seuil.
seed_likers = [
    upsert_user(f"spectateur{i:02d}", f"spectateur{i:02d}@brigi.chat", f"Spectateur{i:02d}@2026!")
    for i in range(1, 9)
]

post, _ = Post.objects.get_or_create(
    author=demo,
    content="Chaque détour peut devenir une direction. Merci à la communauté Brigi+ Chat pour ces échanges.",
)
# Le seed est destiné à préparer une soutenance reproductible : on remet
# volontairement cette publication dans son état pédagogique initial.
Like.objects.filter(post=post).delete()
post.comments.all().delete()
for user in [avenir, *seed_likers]:
    Like.objects.get_or_create(user=user, post=post)

# Une conversation prête à tester depuis le compte demo.
conversation = Conversation.objects.filter(participants=demo).filter(participants=avenir).distinct().first()
if not conversation:
    conversation = Conversation.objects.create()
    ConversationMember.objects.bulk_create([
        ConversationMember(conversation=conversation, user=demo),
        ConversationMember(conversation=conversation, user=avenir),
    ])
if not conversation.messages.exists():
    Message.objects.create(conversation=conversation, sender=avenir, body="Bienvenue dans les discussions privées de Brigi+ Chat.")
    Message.objects.create(conversation=conversation, sender=demo, body="Merci, je peux maintenant répondre sans recharger la page.")

print("Données de démonstration prêtes.")
print("Admin    : admin / Admin@Brigi2026!")
print("Utilisateur 1 : demo / Demo@Brigi2026!")
print("Utilisateur 2 : avenir / Avenir@Brigi2026!")
print(f"Publication de démonstration : #{post.pk} avec {post.likes.count()} likes")
print(f"Discussion de démonstration : #{conversation.pk} entre @demo et @avenir")

"""Modèles métier de Brigi+ Chat.

Le réseau social repose sur cinq concepts : un utilisateur, son profil, une
publication, un like et un commentaire éventuellement rattaché à un parent.
Les contraintes importantes sont placées dans la base et dans ``clean`` afin
de protéger l'application même si une requête contourne l'interface.
"""
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Utilisateur Django avec une adresse e-mail réellement unique."""

    email = models.EmailField("adresse e-mail", unique=True)


class Follow(models.Model):
    """Relation persistante : un membre suit les publications d'un autre."""

    follower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="following_links")
    following = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="follower_links")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["follower", "following"], name="unique_follow_relation")]
        ordering = ["-created_at"]

    def clean(self):
        if self.follower_id == self.following_id:
            raise ValidationError("Un compte ne peut pas se suivre lui-même.")


class Profile(models.Model):
    """Informations publiques complémentaires et avatar de l'utilisateur."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField("photo de profil", upload_to="avatars/", blank=True, null=True)
    bio = models.CharField("biographie", max_length=180, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "profil"
        verbose_name_plural = "profils"

    def __str__(self) -> str:
        return f"Profil de @{self.user.username}"

    @property
    def avatar_url(self) -> str:
        """Renvoie l'image chargée ou l'avatar neutre PWA."""
        return self.avatar.url if self.avatar else "/static/images/avatar-neutral.svg"


class Post(models.Model):
    """Article/publication avec texte obligatoire et illustration optionnelle."""

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
    content = models.TextField("contenu")
    illustration = models.ImageField("image d'illustration", upload_to="posts/", blank=True, null=True)
    created_at = models.DateTimeField("publiée le", default=timezone.now, db_index=True)
    updated_at = models.DateTimeField("modifiée le", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "publication"
        verbose_name_plural = "publications"

    def __str__(self) -> str:
        return f"Publication de @{self.author.username} — {self.content[:45]}"

    @property
    def likes_count(self) -> int:
        return self.likes.count()

    @property
    def comments_count(self) -> int:
        return self.comments.count()

    def is_liked_by(self, user) -> bool:
        """Indique si l'utilisateur courant a déjà aimé la publication."""
        return user.is_authenticated and self.likes.filter(user=user).exists()

    @property
    def has_red_heart(self) -> bool:
        """Règle visuelle du cœur rouge à partir de dix likes."""
        return self.likes_count >= 10


class Like(models.Model):
    """Association unique entre un utilisateur et une publication aimée."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_like_per_user_post"),
        ]
        verbose_name = "like"
        verbose_name_plural = "likes"

    def __str__(self) -> str:
        return f"@{self.user.username} aime la publication #{self.post_id}"


class Comment(models.Model):
    """Commentaire ou réponse de premier niveau maximum."""

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    parent = models.ForeignKey("self", on_delete=models.CASCADE, related_name="replies", blank=True, null=True)
    content = models.TextField("commentaire")
    created_at = models.DateTimeField("écrit le", default=timezone.now)

    class Meta:
        ordering = ["created_at", "pk"]
        verbose_name = "commentaire"
        verbose_name_plural = "commentaires"

    def clean(self) -> None:
        """Empêche les réponses imbriquées et les parents d'une autre publication."""
        if self.parent:
            if self.parent.parent_id:
                raise ValidationError("Une réponse ne peut pas recevoir une autre réponse.")
            if self.parent.post_id != self.post_id:
                raise ValidationError("Le commentaire parent doit appartenir à la même publication.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Commentaire de @{self.author.username} sur #{self.post_id}"


class Conversation(models.Model):
    """Espace privé partagé par au moins deux membres."""

    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, through="ConversationMember", related_name="conversations")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)

    class Meta:
        ordering = ["-updated_at", "-pk"]

    def __str__(self) -> str:
        names = ", ".join(f"@{user.username}" for user in self.participants.all()[:3])
        return f"Discussion {self.pk} — {names}"

    def other_participant(self, user):
        """Renvoie le contact principal dans une conversation privée."""
        return self.participants.exclude(pk=user.pk).first()


class ConversationMember(models.Model):
    """Métadonnées par membre, notamment le dernier message lu."""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="conversation_memberships")
    last_read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["conversation", "user"], name="unique_conversation_member")]


class Message(models.Model):
    """Message texte d'une conversation privée."""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
    body = models.TextField("message", blank=True)
    attachment = models.FileField("fichier joint", upload_to="messages/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["created_at", "pk"]

    def clean(self):
        if not self.body.strip() and not self.attachment:
            raise ValidationError("Un message doit contenir du texte ou une pièce jointe.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

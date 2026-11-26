"""Configuration de l'interface d'administration pour la modération."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Comment, Like, Post, Profile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Administration des comptes avec recherche par identifiant ou e-mail."""

    list_display = ("username", "email", "is_staff", "is_active", "date_joined")
    search_fields = ("username", "email")
    ordering = ("-date_joined",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "bio", "updated_at")
    search_fields = ("user__username", "user__email")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("author", "short_content", "created_at", "likes_total", "comments_total")
    list_filter = ("created_at",)
    search_fields = ("author__username", "content")
    readonly_fields = ("created_at", "updated_at")

    @admin.display(description="contenu")
    def short_content(self, obj):
        return obj.content[:70]

    @admin.display(description="likes")
    def likes_total(self, obj):
        return obj.likes.count()

    @admin.display(description="commentaires")
    def comments_total(self, obj):
        return obj.comments.count()


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "post__content")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "post", "short_content", "parent", "created_at")
    list_filter = ("created_at",)
    search_fields = ("author__username", "content", "post__content")

    @admin.display(description="commentaire")
    def short_content(self, obj):
        return obj.content[:70]

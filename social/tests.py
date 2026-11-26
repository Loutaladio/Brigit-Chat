"""Tests de non-régression des règles essentielles du cahier des charges."""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image
from io import BytesIO

from .models import Comment, Like, Post

User = get_user_model()


class BrigiChatTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", email="alice@test.fr", password="MotDePasse!2026")
        self.other = User.objects.create_user(username="bob", email="bob@test.fr", password="MotDePasse!2026")
        self.post = Post.objects.create(author=self.user, content="Une publication de test.")

    def test_private_feed_redirects_to_login(self):
        response = self.client.get(reverse("feed"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('feed')}")

    def test_empty_publication_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("feed"), {"content": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Post.objects.count(), 1)

    def test_like_is_unique_and_toggle_reaches_red_threshold(self):
        self.client.force_login(self.other)
        self.client.post(reverse("toggle_like", args=[self.post.pk]))
        self.client.post(reverse("toggle_like", args=[self.post.pk]))
        self.assertEqual(Like.objects.count(), 0)
        for index in range(10):
            user = User.objects.create_user(username=f"liker{index}", email=f"liker{index}@test.fr", password="MotDePasse!2026")
            Like.objects.create(user=user, post=self.post)
        self.assertTrue(self.post.has_red_heart)

    def test_other_user_cannot_delete_post(self):
        self.client.force_login(self.other)
        response = self.client.post(reverse("post_delete", args=[self.post.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_registration_requires_matching_passwords_and_unique_email(self):
        response = self.client.post(reverse("register"), {
            "username": "new-user", "email": "alice@test.fr",
            "password1": "MotDePasse!2026", "password2": "different",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="new-user").exists())

    def test_comment_and_one_level_reply_are_allowed(self):
        self.client.force_login(self.other)
        response = self.client.post(reverse("add_comment", args=[self.post.pk]), {"content": "Merci pour ce partage."})
        self.assertEqual(response.status_code, 302)
        parent = Comment.objects.get()
        self.client.post(reverse("add_comment", args=[self.post.pk]), {"content": "Je suis d'accord.", "parent_id": parent.pk})
        reply = Comment.objects.get(parent=parent)
        self.assertEqual(reply.post_id, self.post.pk)
        with self.assertRaises(Exception):
            Comment.objects.create(author=self.user, post=self.post, parent=reply, content="Niveau interdit")

    def test_profile_upload_accepts_small_png(self):
        self.client.force_login(self.user)
        image_buffer = BytesIO()
        Image.new("RGB", (20, 20), "#00a8b5").save(image_buffer, format="PNG")
        image_buffer.seek(0)
        upload = SimpleUploadedFile("avatar.png", image_buffer.read(), content_type="image/png")
        response = self.client.post(reverse("profile_edit"), {"bio": "J'avance.", "avatar": upload})
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.profile.avatar.name)

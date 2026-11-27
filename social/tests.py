"""Tests de non-régression des règles essentielles du cahier des charges."""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image
from io import BytesIO

from .models import Comment, Conversation, Follow, Like, Message, Post

User = get_user_model()


class BrigiChatTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", email="alice@test.fr", password="MotDePasse!2026")
        self.other = User.objects.create_user(username="bob", email="bob@test.fr", password="MotDePasse!2026")
        self.post = Post.objects.create(author=self.user, content="Une publication de test.")

    def test_private_feed_redirects_to_login(self):
        response = self.client.get(reverse("feed"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('feed')}")

    def test_v0_entrypoint_redirects_to_real_application(self):
        response = self.client.get(reverse("design_v0"))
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

    def test_article_accepts_small_png_illustration(self):
        """Un article peut associer une image d'illustration valide."""
        self.client.force_login(self.user)
        image_buffer = BytesIO()
        Image.new("RGB", (40, 30), "#10232a").save(image_buffer, format="PNG")
        image_buffer.seek(0)
        upload = SimpleUploadedFile("illustration.png", image_buffer.read(), content_type="image/png")
        response = self.client.post(reverse("post_create"), {"content": "Un article illustré.", "illustration": upload})
        self.assertEqual(response.status_code, 302)
        article = Post.objects.get(content="Un article illustré.")
        self.assertTrue(article.illustration.name.startswith("posts/"))

    def test_private_conversation_can_send_and_poll_message(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("conversation_with_user", args=[self.other.username]))
        self.assertEqual(response.status_code, 200)
        conversation = Conversation.objects.get()
        sent = self.client.post(reverse("send_message", args=[conversation.pk]), {"body": "Bonjour en direct."}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(sent.status_code, 200)
        self.assertEqual(Message.objects.get().body, "Bonjour en direct.")
        polled = self.client.get(reverse("conversation_messages", args=[conversation.pk]) + "?after=0")
        self.assertEqual(polled.status_code, 200)
        self.assertEqual(polled.json()["messages"][0]["body"], "Bonjour en direct.")

    def test_conversation_list_displays_other_participant(self):
        self.client.force_login(self.user)
        self.client.get(reverse("conversation_with_user", args=[self.other.username]))
        response = self.client.get(reverse("conversations"))
        self.assertContains(response, "@bob")
        self.assertEqual(response.context["memberships"][0].contact, self.other)

    def test_private_conversation_is_forbidden_to_non_participant(self):
        self.client.force_login(self.user)
        self.client.get(reverse("conversation_with_user", args=[self.other.username]))
        conversation = Conversation.objects.get()
        outsider = User.objects.create_user(username="charlie", email="charlie@test.fr", password="MotDePasse!2026")
        self.client.force_login(outsider)
        response = self.client.post(reverse("send_message", args=[conversation.pk]), {"body": "Intrusion"})
        self.assertEqual(response.status_code, 404)

    def test_member_can_follow_and_unfollow_account(self):
        self.client.force_login(self.user)
        follow_url = reverse("toggle_follow", args=[self.other.username])
        response = self.client.post(follow_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.json()["following"], True)
        self.assertTrue(Follow.objects.filter(follower=self.user, following=self.other).exists())
        response = self.client.post(follow_url, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(response.json()["following"], False)
        self.assertFalse(Follow.objects.exists())

    def test_following_feed_only_contains_followed_accounts_and_self(self):
        Follow.objects.create(follower=self.user, following=self.other)
        Post.objects.create(author=self.other, content="Publication suivie")
        outsider = User.objects.create_user(username="charlie", email="charlie@test.fr", password="MotDePasse!2026")
        Post.objects.create(author=outsider, content="Publication non suivie")
        self.client.force_login(self.user)
        response = self.client.get(reverse("feed") + "?scope=following")
        self.assertContains(response, "Publication suivie")
        self.assertNotContains(response, "Publication non suivie")

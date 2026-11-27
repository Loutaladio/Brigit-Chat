"""Routes publiques et privées de l'application sociale."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("connexion/", views.login_view, name="login"),
    path("inscription/", views.register_view, name="register"),
    path("deconnexion/", views.logout_view, name="logout"),
    path("fil/", views.feed, name="feed"),
    path("publier/", views.post_create, name="post_create"),
    path("publications/<int:pk>/", views.post_detail, name="post_detail"),
    path("publications/<int:pk>/modifier/", views.post_update, name="post_update"),
    path("publications/<int:pk>/supprimer/", views.post_delete, name="post_delete"),
    path("publications/<int:pk>/like/", views.toggle_like, name="toggle_like"),
    path("publications/<int:pk>/commenter/", views.add_comment, name="add_comment"),
    path("commentaires/<int:pk>/supprimer/", views.comment_delete, name="comment_delete"),
    path("profil/", views.profile_view, name="profile"),
    path("profil/modifier/", views.profile_edit, name="profile_edit"),
    # La route statique d'édition doit précéder cette route dynamique.
    path("profil/<str:username>/", views.profile_view, name="profile_user"),
    path("communaute/", views.community, name="community"),
    path("communaute/<str:username>/suivre/", views.toggle_follow, name="toggle_follow"),
    path("discussions/", views.conversations, name="conversations"),
    path("discussions/<str:username>/", views.conversations, name="conversation_with_user"),
    path("discussions/<int:conversation_id>/envoyer/", views.send_message, name="send_message"),
    path("discussions/<int:conversation_id>/messages/", views.conversation_messages, name="conversation_messages"),
    # La maquette V0 reste une référence de design, jamais l'application réelle.
    path("v0/", views.design_v0, name="design_v0"),
]

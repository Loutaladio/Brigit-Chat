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
]

"""Vues MVT de Brigi+ Chat.

Chaque route interne est protégée par ``login_required`` et toutes les
mutations passent par POST + CSRF. Les droits d'édition/suppression sont
vérifiés dans la requête serveur, jamais seulement dans le template.
"""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import CommentForm, LoginForm, PostForm, ProfileForm, RegisterForm
from .models import Comment, Like, Post

User = get_user_model()


def landing(request):
    """Affiche la landing publique ou redirige l'utilisateur déjà connecté."""
    if request.user.is_authenticated:
        return redirect("feed")
    return render(request, "landing.html")


def login_view(request):
    """Connecte un utilisateur avec un message français en cas d'échec."""
    if request.user.is_authenticated:
        return redirect("feed")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Bon retour, @{form.get_user().username}.")
        return redirect(request.GET.get("next") or "feed")
    if request.method == "POST" and form.errors:
        form.add_error(None, "Identifiants incorrects. Vérifiez votre nom d'utilisateur et votre mot de passe.")
    return render(request, "registration/login.html", {"form": form})


def register_view(request):
    """Crée un compte puis connecte automatiquement son propriétaire."""
    if request.user.is_authenticated:
        return redirect("feed")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Votre compte est prêt. Bienvenue dans la communauté.")
        return redirect("feed")
    return render(request, "registration/register.html", {"form": form})


@require_POST
def logout_view(request):
    """Déconnecte via POST afin d'éviter une déconnexion involontaire par un lien."""
    logout(request)
    messages.info(request, "Vous êtes maintenant déconnecté.")
    return redirect("landing")


@login_required
def feed(request):
    """Affiche les publications paginées et traite le formulaire de publication."""
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Votre publication est en ligne.")
            return redirect("feed")
    else:
        form = PostForm()

    posts = Post.objects.select_related("author", "author__profile").prefetch_related("likes", "comments__author__profile")
    page = Paginator(posts, 10).get_page(request.GET.get("page"))
    # Le template reçoit un booléen prêt à afficher : aucun droit n'est déduit
    # de l'interface, le calcul vient bien de la session authentifiée.
    for post in page:
        post.user_liked = post.likes.filter(user=request.user).exists()
    return render(request, "social/feed.html", {"form": form, "page_obj": page})


@login_required
def post_detail(request, pk):
    """Affiche une publication et ses commentaires avec une seule profondeur."""
    post = get_object_or_404(Post.objects.select_related("author", "author__profile"), pk=pk)
    post.user_liked = post.likes.filter(user=request.user).exists()
    comments = post.comments.filter(parent__isnull=True).select_related("author", "author__profile").prefetch_related("replies__author__profile")
    return render(request, "social/post_detail.html", {"post": post, "comments": comments, "comment_form": CommentForm()})


@login_required
def post_create(request):
    """Version dédiée du formulaire de création pour les liens mobiles."""
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("post_detail", pk=post.pk)
    else:
        form = PostForm()
    return render(request, "social/post_form.html", {"form": form, "title": "Nouvelle publication"})


@login_required
def post_update(request, pk):
    """Modifie uniquement une publication appartenant à l'utilisateur courant."""
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Votre publication a été modifiée.")
        return redirect("post_detail", pk=post.pk)
    return render(request, "social/post_form.html", {"form": form, "title": "Modifier la publication", "post": post})


@login_required
@require_POST
def post_delete(request, pk):
    """Supprime uniquement une publication appartenant à l'utilisateur courant."""
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, "La publication a été supprimée.")
    return redirect("feed")


@login_required
@require_POST
def toggle_like(request, pk):
    """Ajoute ou retire le like puis renvoie les compteurs pour le bouton dynamique."""
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    count = post.likes.count()
    payload = {"liked": created, "count": count, "red_heart": count >= 10}
    if request.headers.get("x-requested-with") == "XMLHttpRequest" or request.headers.get("accept", "").startswith("application/json"):
        return JsonResponse(payload)
    return redirect(request.META.get("HTTP_REFERER", "feed"))


@login_required
@require_POST
def add_comment(request, pk):
    """Crée un commentaire ou une réponse en vérifiant le parent côté serveur."""
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    parent_id = request.POST.get("parent_id") or None
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        if parent_id:
            parent = get_object_or_404(Comment, pk=parent_id, post=post, parent__isnull=True)
            comment.parent = parent
        try:
            comment.save()
            messages.success(request, "Votre commentaire a été ajouté.")
        except IntegrityError:
            messages.error(request, "Impossible d'ajouter ce commentaire.")
    else:
        messages.error(request, form.errors.get("content", ["Le commentaire est invalide."])[0])
    return redirect(f"/publications/{post.pk}/#commentaires")


@login_required
@require_POST
def comment_delete(request, pk):
    """Supprime uniquement un commentaire écrit par l'utilisateur connecté."""
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_id = comment.post_id
    comment.delete()
    messages.success(request, "Le commentaire a été supprimé.")
    return redirect("post_detail", pk=post_id)


@login_required
def profile_view(request, username=None):
    """Affiche le profil demandé ou celui de l'utilisateur connecté."""
    profile_user = get_object_or_404(User.objects.select_related("profile"), username=username) if username else request.user
    posts = profile_user.posts.select_related("author", "author__profile").prefetch_related("likes", "comments")
    for post in posts:
        post.user_liked = post.likes.filter(user=request.user).exists()
    return render(request, "social/profile.html", {"profile_user": profile_user, "posts": posts})


@login_required
def profile_edit(request):
    """Permet de changer sa bio et sa photo après validation Pillow."""
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user.profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Votre profil a été mis à jour.")
        return redirect("profile")
    return render(request, "social/profile_edit.html", {"form": form})

# Brigi+ Chat — Explication du code pour la soutenance

## 1. Architecture générale MVT

Django sépare le projet en **Modèles**, **Vues** et **Templates**. Le navigateur appelle une URL ; Django choisit une vue ; la vue lit ou modifie les modèles ; elle rend ensuite un template HTML avec un contexte.

- `manage.py` : lance les commandes Django.
- `project/settings.py` : configure sécurité, SQLite, statiques, médias, langue et utilisateur personnalisé.
- `project/urls.py` : raccorde l'administration et les routes de l'application.
- `project/wsgi.py` / `asgi.py` : points d'entrée pour le serveur de production.
- `social/` : application métier du réseau social.
- `templates/` : interface HTML réutilisable.
- `static/` : CSS, JavaScript, manifeste PWA, service worker et icônes.

## 2. Modèles (`social/models.py`)

`User` étend `AbstractUser` et rend l'e-mail unique. `Profile` stocke la biographie et l'image avec une relation OneToOne : chaque compte possède exactement un profil. `Post` stocke l'auteur, le contenu et les dates. `Like` relie un utilisateur à une publication.

La contrainte `UniqueConstraint(fields=["user", "post"])` empêche en base le double like. `Comment` possède un `parent` auto-référencé. Sa méthode `clean()` interdit un deuxième niveau de réponse et vérifie que le parent appartient à la même publication.

La propriété `has_red_heart` applique la règle pédagogique du projet : `likes_count >= 10`.

## 3. Formulaires (`social/forms.py`)

Les formulaires centralisent les validations côté serveur : double mot de passe, e-mail unique, contenu non vide, taille d'image de 2 Mo, type JPG/PNG et vérification Pillow. Même si JavaScript est désactivé, ces règles restent actives.

## 4. Vues (`social/views.py`)

Les vues privées portent `@login_required`. Les suppressions et modifications utilisent `get_object_or_404(..., author=request.user)` : un utilisateur ne peut donc jamais agir sur le contenu d'un autre en changeant seulement l'URL.

`feed()` utilise `Paginator(posts, 10)` pour afficher dix publications par page. `toggle_like()` utilise `get_or_create()` puis supprime l'association si elle existait déjà. Il renvoie du JSON au JavaScript pour mettre à jour le compteur sans rechargement.

`add_comment()` accepte un `parent_id`, mais récupère ce parent avec `parent__isnull=True` : il est impossible de créer une réponse à une réponse.

## 5. Templates

`base.html` contient le shell commun, la navigation desktop, la barre mobile, les messages et l'enregistrement PWA. `_post_card.html` est un composant partagé par le fil, le profil et le détail. Cela évite de dupliquer la logique visuelle du like, du cœur rouge et des droits auteur.

Les templates utilisent le système de messages Django pour afficher les retours d'action en français.

## 6. Design

`static/css/app.css` définit les tokens `--bg-deep`, `--cyan`, `--crimson` et `--champagne`. La mise en page adopte une navigation latérale sur desktop et une barre fixe basse sur mobile. Les cartes vitrées, les bordures champagne translucides, les surfaces bleu nuit et le cyan d'action construisent la continuité avec l'univers DG Club.

Les zones tactiles mobiles respectent une taille confortable. Les contrastes sont renforcés pour garder la lisibilité sur fond sombre.

## 7. JavaScript et likes

`static/js/app.js` intercepte le formulaire de like, envoie le token CSRF via `FormData`, reçoit `liked`, `count` et `red_heart`, puis met à jour le texte, le compteur et la classe visuelle. Si l'appel AJAX échoue, le formulaire classique est soumis pour préserver la fonctionnalité.

Le même fichier ouvre les formulaires de réponse et demande une confirmation avant suppression.

## 8. PWA

`manifest.json` donne un nom court, une couleur de thème, un mode standalone, une URL de démarrage et deux icônes. `service-worker.js` met en cache l'app shell et tente d'abord le réseau ; en cas de coupure, il restitue les ressources déjà visitées.

## 9. Administration et seed

`social/admin.py` fournit des listes, filtres et recherches pour utilisateurs, profils, publications, likes et commentaires. `seed_demo.py` crée les comptes de soutenance, un administrateur, huit comptes techniques et neuf likes sur une publication afin de montrer le passage à dix.

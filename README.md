# Brigi+ Chat

Application de réseau social Django/PWA — « L'échec est aussi une bénédiction ».
Projet de **DG Club**, développé par **Danick Arcel Loutaladio**.

## Fonctionnalités

- Comptes : inscription avec e-mail unique, connexion, déconnexion par POST.
- Profils : bio et photo JPG/PNG (2 Mo maximum, vérification Pillow), avatar neutre par défaut.
- Fil d'actualité paginé (10 publications par page), texte et illustration optionnelle.
- Likes sans rechargement (`fetch` + `JsonResponse`), un like par membre et par publication, cœur rouge à partir de 10.
- Commentaires et réponses sur un seul niveau, modération par l'auteur.
- Communauté : annuaire des membres et abonnements.
- Messagerie privée : envoi instantané et actualisation par interrogation du serveur toutes les 2 secondes.
- Administration Django pour modérer comptes, profils, publications, likes, commentaires et messages.
- PWA Android : `manifest.json`, service worker et interface responsive.

## Démarrage rapide

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python seed_demo.py
python manage.py runserver
```

Ouvrir <http://127.0.0.1:8000/>.

Les comptes de démonstration sont documentés dans `GUIDE_INSTALLATION_ET_UTILISATION.md`.
L'explication détaillée du code se trouve dans `EXPLICATION_CODE_SOUTENANCE.md`.

## Tests

```bash
python manage.py test
```

Les tests couvrent la redirection des visiteurs, le refus des publications vides, l'unicité du like
et le seuil du cœur rouge, les droits de suppression, l'inscription, les réponses à un seul niveau
et l'envoi d'une photo de profil.

## Structure

| Dossier | Rôle |
|---|---|
| `project/` | Configuration Django (settings, routage, WSGI/ASGI). |
| `social/` | Modèles, formulaires, vues, tests et migrations. |
| `templates/` | Gabarits HTML partagés et pages de l'application. |
| `static/` | CSS, JavaScript, manifeste PWA, service worker et icônes. |
| `seed_demo.py` | Comptes et données de démonstration pour la soutenance. |

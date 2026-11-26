# Brigi+ Chat — Guide d'installation et d'utilisation

## 1. Pré-requis

- Python 3.12 ou plus récent compatible avec la contrainte Python du projet.
- `pip` et un terminal.
- SQLite est inclus avec Python.

## 2. Installation locale

```bash
git clone <votre-depot>
cd brigi-plus-chat
python3 -m venv .venv
source .venv/bin/activate       # Windows : .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env            # puis adaptez les valeurs en production
python manage.py migrate
python seed_demo.py
python manage.py runserver
```

Ouvrez ensuite `http://127.0.0.1:8000/`.

## 3. Comptes de soutenance

| Rôle | Identifiant | Mot de passe |
|---|---|---|
| Administrateur | `admin` | `Admin@Brigi2026!` |
| Utilisateur 1 | `demo` | `Demo@Brigi2026!` |
| Utilisateur 2 | `avenir` | `Avenir@Brigi2026!` |

Le script crée une publication de démonstration avec **9 likes**. Connectez-vous à `demo` ou `avenir`, ouvrez le fil, puis cliquez sur « J'aime » : le cœur rouge apparaît dès le dixième like. Des comptes techniques `spectateur01` à `spectateur08` rendent cette démonstration reproductible.

## 4. Utilisation

- Le visiteur accède seulement à l'accueil, à l'inscription et à la connexion.
- Le fil permet de publier du texte, d'aimer une publication, d'ouvrir les commentaires et de paginer 10 publications par page.
- L'auteur d'une publication peut la modifier ou la supprimer.
- Un commentaire peut recevoir une réponse ; une réponse ne peut pas recevoir une réponse supplémentaire.
- Depuis le profil, une photo JPG/PNG de 2 Mo maximum peut être ajoutée.
- `/admin/` permet de modérer les comptes, profils, publications, likes et commentaires.

## 5. Installation Android (PWA)

Depuis Chrome Android, ouvrez le lien HTTPS de l'application puis utilisez « Ajouter à l'écran d'accueil ». Le fichier `static/manifest.json`, les icônes 192/512 px et `static/service-worker.js` sont déjà configurés.

## 6. Production

Le `Dockerfile` lance les migrations, collecte les statiques puis démarre Gunicorn. Définissez impérativement `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` sur l'hébergeur.

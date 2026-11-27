"""Formulaires de Brigi+ Chat : validation côté serveur et libellés français."""
from PIL import Image, UnidentifiedImageError
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

from .models import Comment, Message, Post, Profile

User = get_user_model()


class LoginForm(AuthenticationForm):
    """Formulaire de connexion aux libellés adaptés à l'interface."""

    username = forms.CharField(label="Nom d'utilisateur", widget=forms.TextInput(attrs={"autocomplete": "username"}))
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))


class RegisterForm(forms.ModelForm):
    """Création d'un compte avec e-mail unique et double vérification du mot de passe."""

    password1 = forms.CharField(label="Mot de passe", widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), min_length=8)
    password2 = forms.CharField(label="Confirmer le mot de passe", widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}), min_length=8)

    class Meta:
        model = User
        fields = ("username", "email")
        labels = {"username": "Nom d'utilisateur", "email": "Adresse e-mail"}
        widgets = {
            "username": forms.TextInput(attrs={"autocomplete": "username"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_email(self):
        """Refuse un e-mail déjà présent, sans distinguer les majuscules."""
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password1") and cleaned.get("password2") and cleaned["password1"] != cleaned["password2"]:
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class PostForm(forms.ModelForm):
    """Article avec texte obligatoire et image d'illustration facultative."""

    class Meta:
        model = Post
        fields = ("content", "illustration")
        labels = {"content": "Votre publication", "illustration": "Image d'illustration"}
        widgets = {"content": forms.Textarea(attrs={"rows": 4, "placeholder": "Partagez ce qui vous fait avancer…"}), "illustration": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png"})}

    def clean_content(self):
        content = self.cleaned_data.get("content", "").strip()
        if not content:
            raise forms.ValidationError("Une publication ne peut pas être vide.")
        return content

    def clean_illustration(self):
        """Accepte uniquement une image réelle JPG/PNG jusqu'à 5 Mo."""
        illustration = self.cleaned_data.get("illustration")
        if not illustration:
            return illustration
        if illustration.size > 5 * 1024 * 1024:
            raise forms.ValidationError("L'image d'illustration ne doit pas dépasser 5 Mo.")
        if illustration.content_type not in {"image/jpeg", "image/png"}:
            raise forms.ValidationError("L'illustration doit être au format JPG ou PNG.")
        try:
            image = Image.open(illustration)
            image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise forms.ValidationError("Le fichier envoyé n'est pas une image valide.") from exc
        illustration.seek(0)
        return illustration


class CommentForm(forms.ModelForm):
    """Commentaire court utilisé sur la page détail."""

    class Meta:
        model = Comment
        fields = ("content",)
        labels = {"content": "Votre commentaire"}
        widgets = {"content": forms.Textarea(attrs={"rows": 2, "placeholder": "Répondez avec bienveillance…"})}

    def clean_content(self):
        content = self.cleaned_data.get("content", "").strip()
        if not content:
            raise forms.ValidationError("Le commentaire ne peut pas être vide.")
        return content


class ProfileForm(forms.ModelForm):
    """Modification de la biographie et photo de profil (JPG/PNG, 2 Mo)."""

    class Meta:
        model = Profile
        fields = ("bio", "avatar")
        labels = {"bio": "Bio", "avatar": "Photo de profil"}
        widgets = {"bio": forms.TextInput(attrs={"placeholder": "Une phrase qui vous ressemble…"})}

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if not avatar:
            return avatar
        if avatar.size > 2 * 1024 * 1024:
            raise forms.ValidationError("La photo ne doit pas dépasser 2 Mo.")
        if avatar.content_type not in {"image/jpeg", "image/png"}:
            raise forms.ValidationError("Seuls les formats JPG et PNG sont acceptés.")
        try:
            image = Image.open(avatar)
            image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise forms.ValidationError("Le fichier envoyé n'est pas une image valide.") from exc
        avatar.seek(0)
        return avatar


class MessageForm(forms.ModelForm):
    """Message privé texte ou fichier, avec taille d'upload contrôlée."""

    class Meta:
        model = Message
        fields = ("body", "attachment")
        labels = {"body": "Message", "attachment": "Pièce jointe"}
        widgets = {
            "body": forms.TextInput(attrs={"placeholder": "Écrire un message…", "autocomplete": "off"}),
            "attachment": forms.ClearableFileInput(attrs={"accept": "image/*,video/*,audio/*,.pdf,.doc,.docx,.zip"}),
        }

    def clean_attachment(self):
        attachment = self.cleaned_data.get("attachment")
        if attachment and attachment.size > 10 * 1024 * 1024:
            raise forms.ValidationError("La pièce jointe ne doit pas dépasser 10 Mo.")
        return attachment

    def clean_body(self):
        return self.cleaned_data.get("body", "").strip()

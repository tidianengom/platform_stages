from django.contrib.auth.models import AbstractUser
from django.db import models


class HorodatageModel(models.Model):
    """Classe ABSTRAITE : factorise les dates de création/modification.
    Elle ne crée pas de table, ses champs sont copiés dans les classes filles (héritage)."""
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(AbstractUser):
    """Classe Utilisateur : infos communes + rôle (RG1 : un seul rôle)."""

    class Role(models.TextChoices):
        ETUDIANT = 'etudiant', 'Étudiant'
        ENTREPRISE = 'entreprise', 'Entreprise'
        ADMIN = 'admin', 'Administrateur'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ETUDIANT)
    telephone = models.CharField(max_length=20, blank=True)

    def save(self, *args, **kwargs):
        # Un superuser créé avec "createsuperuser" est automatiquement admin
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    # Méthodes métier (encapsulation : on n'écrit pas user.role == ... partout)
    def is_etudiant(self):
        return self.role == self.Role.ETUDIANT

    def is_entreprise(self):
        return self.role == self.Role.ENTREPRISE

    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Etudiant(HorodatageModel):
    """Profil étudiant, lié en 1-1 à User."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='etudiant')
    formation = models.CharField(max_length=150)
    competences = models.TextField(blank=True, help_text="Séparées par des virgules")

    def liste_competences(self):
        return [c.strip() for c in self.competences.split(',') if c.strip()]

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Entreprise(HorodatageModel):
    """Profil entreprise, lié en 1-1 à User."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='entreprise')
    nom = models.CharField(max_length=150)
    secteur = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    site_web = models.URLField(blank=True)

    def __str__(self):
        return self.nom
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import Etudiant, HorodatageModel
from offers.models import Offre


class Candidature(HorodatageModel):
    class Statut(models.TextChoices):
        SOUMISE = 'soumise', 'Soumise'
        EN_COURS = 'en_cours', "En cours d'étude"
        ACCEPTEE = 'acceptee', 'Acceptée'
        REFUSEE = 'refusee', 'Refusée'

    etudiant = models.ForeignKey(Etudiant, on_delete=models.CASCADE, related_name='candidatures')
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='candidatures')
    message = models.TextField(blank=True, verbose_name="Lettre de motivation")
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.SOUMISE)

    class Meta:
        ordering = ['-cree_le']
        constraints = [
            # RG4 : interdit en base de données de postuler deux fois à la même offre
            models.UniqueConstraint(fields=['etudiant', 'offre'], name='candidature_unique'),
        ]

    def clean(self):
        # RG3 : on ne postule qu'à une offre ouverte (vérifié à la création seulement)
        if self._state.adding and not self.offre.est_ouverte():
            raise ValidationError("Cette offre n'accepte plus de candidatures.")

    def __str__(self):
        return f"{self.etudiant} → {self.offre.titre} ({self.get_statut_display()})"
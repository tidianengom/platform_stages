from django.db import models
from django.utils import timezone

from accounts.models import Entreprise, HorodatageModel


class Offre(HorodatageModel):
    class Type(models.TextChoices):
        STAGE = 'stage', 'Stage'
        EMPLOI = 'emploi', 'Emploi'

    class Statut(models.TextChoices):
        PUBLIEE = 'publiee', 'Publiée'
        CLOTUREE = 'cloturee', 'Clôturée'
        SUSPENDUE = 'suspendue', 'Suspendue (modération)'

    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='offres')
    titre = models.CharField(max_length=200)
    description = models.TextField()
    type = models.CharField(max_length=10, choices=Type.choices)
    localisation = models.CharField(max_length=150)
    date_limite = models.DateField()
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.PUBLIEE)

    class Meta:
        ordering = ['-cree_le']   # les plus récentes d'abord

    def est_ouverte(self):
        """Une offre accepte des candidatures si publiée ET non expirée (RG3)."""
        return self.statut == self.Statut.PUBLIEE and self.date_limite >= timezone.localdate()

    def cloturer(self):
        self.statut = self.Statut.CLOTUREE
        self.save()

    def __str__(self):
        return f"{self.titre} - {self.entreprise.nom}"
from django import forms
from django.utils import timezone

from .models import Offre


class OffreForm(forms.ModelForm):
    class Meta:
        model = Offre
        # "entreprise" et "statut" sont exclus : ils sont gérés par la vue
        fields = ('titre', 'description', 'type', 'localisation', 'date_limite')
        widgets = {
            'date_limite': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'description': forms.Textarea(attrs={'rows': 5}),
        }

    def clean_date_limite(self):
        date = self.cleaned_data['date_limite']
        # On vérifie seulement à la création (une vieille offre doit rester modifiable)
        if not self.instance.pk and date < timezone.localdate():
            raise forms.ValidationError("La date limite ne peut pas être dans le passé.")
        return date


class RechercheOffreForm(forms.Form):
    """Formulaire de recherche (méthode GET). Tous les champs sont facultatifs."""
    q = forms.CharField(required=False, label="Mot-clé")
    type = forms.ChoiceField(required=False, choices=[('', 'Tous types')] + Offre.Type.choices)
    secteur = forms.CharField(required=False, label="Secteur")
    localisation = forms.CharField(required=False)
    date_limite = forms.DateField(required=False, label="Date limite avant le",
                                  widget=forms.DateInput(attrs={'type': 'date'}))
from django import forms

from .models import Candidature


class CandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = ('message',)   # étudiant et offre sont fixés par la vue
        widgets = {'message': forms.Textarea(attrs={'rows': 6})}


class StatutCandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = ('statut',)
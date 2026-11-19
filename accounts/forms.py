from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import User, Etudiant, Entreprise


class InscriptionEtudiantForm(UserCreationForm):
    formation = forms.CharField(max_length=150)
    competences = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False,
                                  help_text="Séparées par des virgules")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    @transaction.atomic   # tout ou rien : User + profil créés ensemble
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.ETUDIANT
        user.save()
        Etudiant.objects.create(user=user,
                                formation=self.cleaned_data['formation'],
                                competences=self.cleaned_data['competences'])
        return user


class InscriptionEntrepriseForm(UserCreationForm):
    nom = forms.CharField(max_length=150, label="Nom de l'entreprise")
    secteur = forms.CharField(max_length=100)
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)
    site_web = forms.URLField(required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.ENTREPRISE
        user.save()
        Entreprise.objects.create(user=user,
                                  nom=self.cleaned_data['nom'],
                                  secteur=self.cleaned_data['secteur'],
                                  description=self.cleaned_data['description'],
                                  site_web=self.cleaned_data['site_web'])
        return user


class ProfilUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'telephone')


class ProfilEtudiantForm(forms.ModelForm):
    class Meta:
        model = Etudiant
        fields = ('formation', 'competences')


class ProfilEntrepriseForm(forms.ModelForm):
    class Meta:
        model = Entreprise
        fields = ('nom', 'secteur', 'description', 'site_web')
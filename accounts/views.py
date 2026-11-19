from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.generic import CreateView

from .forms import (InscriptionEtudiantForm, InscriptionEntrepriseForm,
                    ProfilUserForm, ProfilEtudiantForm, ProfilEntrepriseForm)


class BaseInscriptionView(CreateView):
    """Classe de base : connecte automatiquement l'utilisateur après inscription."""
    template_name = 'accounts/inscription.html'
    titre = ''

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, "Compte créé avec succès. Bienvenue !")
        return redirect('dashboard')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = self.titre
        return ctx


class InscriptionEtudiantView(BaseInscriptionView):
    form_class = InscriptionEtudiantForm
    titre = "Inscription étudiant"


class InscriptionEntrepriseView(BaseInscriptionView):
    form_class = InscriptionEntrepriseForm
    titre = "Inscription entreprise"


@login_required
def dashboard(request):
    """Aiguillage : chaque rôle est envoyé vers son tableau de bord.
    (Les vraies pages seront construites en partie 5 ; pour l'instant, page simple.)"""
    return render(request, 'accounts/dashboard.html')


@login_required
def profil(request):
    user = request.user
    # Selon le rôle, on choisit le profil et son formulaire
    if user.is_etudiant():
        instance, FormProfil = user.etudiant, ProfilEtudiantForm
    elif user.is_entreprise():
        instance, FormProfil = user.entreprise, ProfilEntrepriseForm
    else:
        instance, FormProfil = None, None

    form_user = ProfilUserForm(request.POST or None, instance=user)
    form_profil = FormProfil(request.POST or None, instance=instance) if FormProfil else None

    if request.method == 'POST':
        if form_user.is_valid() and (form_profil is None or form_profil.is_valid()):
            form_user.save()
            if form_profil:
                form_profil.save()
            messages.success(request, "Profil mis à jour.")
            return redirect('profil')

    return render(request, 'accounts/profil.html',
                  {'form_user': form_user, 'form_profil': form_profil})
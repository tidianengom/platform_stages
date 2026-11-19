from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.generic import CreateView
from django.db.models import Count


from .forms import (InscriptionEtudiantForm, InscriptionEntrepriseForm,
                    ProfilUserForm, ProfilEtudiantForm, ProfilEntrepriseForm)
from accounts.models import User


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
    """Aiguillage : chaque rôle a son tableau de bord et ses statistiques."""
    # Import local pour éviter les imports circulaires entre apps
    from offers.models import Offre
    from applications.models import Candidature

    user = request.user
    ctx = {}

    if user.is_etudiant():
        cands = user.etudiant.candidatures.all()
        ctx['stats'] = {
            'total': cands.count(),
            'en_attente': cands.filter(statut__in=['soumise', 'en_cours']).count(),
            'acceptees': cands.filter(statut='acceptee').count(),
            'refusees': cands.filter(statut='refusee').count(),
        }
        ctx['dernieres'] = cands.select_related('offre')[:5]
        template = 'accounts/dashboard_etudiant.html'

    elif user.is_entreprise():
        offres = user.entreprise.offres.all()
        cands = Candidature.objects.filter(offre__entreprise=user.entreprise)
        ctx['stats'] = {
            'offres_total': offres.count(),
            'offres_publiees': offres.filter(statut='publiee').count(),
            'candidatures': cands.count(),
            'a_traiter': cands.filter(statut='soumise').count(),
        }
        # Nombre de candidatures par offre
        ctx['par_offre'] = offres.annotate(nb=Count('candidatures')).order_by('-nb')[:5]
        template = 'accounts/dashboard_entreprise.html'

    else:  # administrateur
        ctx['stats'] = {
            'etudiants': User.objects.filter(role='etudiant').count(),
            'entreprises': User.objects.filter(role='entreprise').count(),
            'offres': Offre.objects.count(),
            'offres_publiees': Offre.objects.filter(statut='publiee').count(),
            'candidatures': Candidature.objects.count(),
        }
        ctx['par_statut'] = (Candidature.objects.values('statut')
                             .annotate(nb=Count('id')).order_by('-nb'))
        ctx['offres_a_moderer'] = Offre.objects.select_related('entreprise')[:10]
        template = 'accounts/dashboard_admin.html'

    return render(request, template, ctx)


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
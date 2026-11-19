from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import ListView

from accounts.permissions import EtudiantRequiredMixin, EntrepriseRequiredMixin
from offers.models import Offre
from .forms import CandidatureForm, StatutCandidatureForm
from .models import Candidature


class PostulerView(EtudiantRequiredMixin, View):
    """RG3 + RG4 : seul un étudiant postule, à une offre ouverte, une seule fois."""
    template_name = 'applications/postuler.html'

    def get_offre(self, pk):
        return get_object_or_404(Offre, pk=pk, statut=Offre.Statut.PUBLIEE)

    def get(self, request, pk):
        offre = self.get_offre(pk)
        if not self.peut_postuler(request, offre):
            return redirect('offre_detail', pk=pk)
        return render(request, self.template_name,
                      {'offre': offre, 'form': CandidatureForm()})

    def post(self, request, pk):
        offre = self.get_offre(pk)
        if not self.peut_postuler(request, offre):
            return redirect('offre_detail', pk=pk)

        # On crée l'instance AVANT la validation, avec étudiant et offre déjà renseignés
        candidature = Candidature(etudiant=request.user.etudiant, offre=offre)
        form = CandidatureForm(request.POST, instance=candidature)

        if form.is_valid():          # clean() fonctionne : l'offre est présente
            try:
                form.save()
            except IntegrityError:   # filet de sécurité (contrainte unique en base)
                messages.error(request, "Vous avez déjà postulé à cette offre.")
            else:
                messages.success(request, "Candidature envoyée !")
                return redirect('mes_candidatures')
        return render(request, self.template_name, {'offre': offre, 'form': form})
    
    def peut_postuler(self, request, offre):
        if not offre.est_ouverte():
            messages.error(request, "Cette offre n'accepte plus de candidatures.")
            return False
        if Candidature.objects.filter(etudiant=request.user.etudiant, offre=offre).exists():
            messages.warning(request, "Vous avez déjà postulé à cette offre.")
            return False
        return True


class MesCandidaturesView(EtudiantRequiredMixin, ListView):
    template_name = 'applications/mes_candidatures.html'
    context_object_name = 'candidatures'

    def get_queryset(self):
        return (self.request.user.etudiant.candidatures
                .select_related('offre', 'offre__entreprise'))


class CandidaturesRecuesView(EntrepriseRequiredMixin, ListView):
    """RG5 : uniquement les candidatures des offres de l'entreprise connectée."""
    template_name = 'applications/candidatures_recues.html'
    context_object_name = 'candidatures'

    def get_queryset(self):
        qs = (Candidature.objects
              .filter(offre__entreprise=self.request.user.entreprise)
              .select_related('etudiant__user', 'offre'))
        offre_id = self.request.GET.get('offre')
        if offre_id:
            qs = qs.filter(offre_id=offre_id)
        return qs


class ChangerStatutView(EntrepriseRequiredMixin, View):
    """RG5 : l'entreprise propriétaire change le statut (POST uniquement)."""
    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk,
                                        offre__entreprise=request.user.entreprise)
        form = StatutCandidatureForm(request.POST, instance=candidature)
        if form.is_valid():
            form.save()
            messages.success(request, "Statut mis à jour.")
        else:
            messages.error(request, "Statut invalide.")
        return redirect('candidatures_recues')
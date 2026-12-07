from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from accounts.models import Entreprise, Etudiant

from accounts.permissions import EntrepriseRequiredMixin
from .forms import OffreForm, RechercheOffreForm
from .models import Offre


class AccueilView(ListView):
    """Page d'accueil PUBLIQUE (pas de LoginRequiredMixin) :
    description de la plateforme + dernières offres ouvertes + chiffres clés."""
    model = Offre
    template_name = 'offers/accueil.html'
    context_object_name = 'offres'

    def offres_ouvertes(self):
        return Offre.objects.filter(statut=Offre.Statut.PUBLIEE,
                                    date_limite__gte=timezone.localdate())

    def get_queryset(self):
        # Les 6 plus récentes (le tri -cree_le vient du Meta du modèle)
        return self.offres_ouvertes().select_related('entreprise')[:6]

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['nb_offres'] = self.offres_ouvertes().count()
        ctx['nb_entreprises'] = Entreprise.objects.count()
        ctx['nb_etudiants'] = Etudiant.objects.count()
        return ctx
    
class OffreListView(LoginRequiredMixin, ListView):
    """Liste des offres ouvertes + recherche multicritère + pagination."""
    model = Offre
    template_name = 'offers/offre_list.html'
    context_object_name = 'offres'
    paginate_by = 6

    def get_queryset(self):
        # Seules les offres publiées et non expirées sont visibles dans la liste
        qs = (Offre.objects.filter(statut=Offre.Statut.PUBLIEE,
                                   date_limite__gte=timezone.localdate())
              .select_related('entreprise'))
        self.form = RechercheOffreForm(self.request.GET)
        if self.form.is_valid():
            d = self.form.cleaned_data
            if d['q']:
                qs = qs.filter(Q(titre__icontains=d['q']) | Q(description__icontains=d['q']))
            if d['type']:
                qs = qs.filter(type=d['type'])
            if d['secteur']:
                qs = qs.filter(entreprise__secteur__icontains=d['secteur'])
            if d['localisation']:
                qs = qs.filter(localisation__icontains=d['localisation'])
            if d['date_limite']:
                qs = qs.filter(date_limite__lte=d['date_limite'])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = self.form
        # Conserve les filtres dans les liens de pagination (sans le paramètre "page")
        params = self.request.GET.copy()
        params.pop('page', None)
        ctx['querystring'] = params.urlencode()
        return ctx


class OffreDetailView(LoginRequiredMixin, DetailView):
    model = Offre
    template_name = 'offers/offre_detail.html'
    context_object_name = 'offre'

    def get_queryset(self):
        user = self.request.user
        qs = Offre.objects.select_related('entreprise')
        # Une offre suspendue/clôturée n'est visible que par son entreprise ou l'admin
        if user.is_admin_role():
            return qs
        if user.is_entreprise():
            return qs.filter(Q(statut=Offre.Statut.PUBLIEE) | Q(entreprise=user.entreprise))
        return qs.filter(statut=Offre.Statut.PUBLIEE)


class MesOffresView(EntrepriseRequiredMixin, ListView):
    """Offres de l'entreprise connectée uniquement."""
    template_name = 'offers/mes_offres.html'
    context_object_name = 'offres'

    def get_queryset(self):
        return self.request.user.entreprise.offres.all()


class OffreCreateView(EntrepriseRequiredMixin, CreateView):
    model = Offre
    form_class = OffreForm
    template_name = 'offers/offre_form.html'
    success_url = reverse_lazy('mes_offres')

    def form_valid(self, form):
        # L'entreprise est celle de l'utilisateur connecté (jamais choisie dans le formulaire)
        form.instance.entreprise = self.request.user.entreprise
        messages.success(self.request, "Offre publiée.")
        return super().form_valid(form)


class ProprietaireOffreMixin:
    """RG2 : limite l'accès aux offres de l'entreprise connectée.
    Une offre qui n'est pas la sienne renvoie une erreur 404."""
    def get_queryset(self):
        return Offre.objects.filter(entreprise=self.request.user.entreprise)


class OffreUpdateView(EntrepriseRequiredMixin, ProprietaireOffreMixin, UpdateView):
    form_class = OffreForm
    template_name = 'offers/offre_form.html'
    success_url = reverse_lazy('mes_offres')

    def form_valid(self, form):
        messages.success(self.request, "Offre modifiée.")
        return super().form_valid(form)


class OffreCloturerView(EntrepriseRequiredMixin, View):
    """Clôture via POST uniquement (une action qui modifie des données ne doit pas être un simple lien)."""
    def post(self, request, pk):
        offre = get_object_or_404(Offre, pk=pk, entreprise=request.user.entreprise)
        offre.cloturer()   # méthode définie dans le modèle (partie 2)
        messages.success(request, "Offre clôturée.")
        return redirect('mes_offres')
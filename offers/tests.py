from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User, Etudiant, Entreprise
from .models import Offre


class OffreBaseTest(TestCase):
    """Données communes : 1 étudiant, 2 entreprises, 1 offre de l'entreprise A."""
    def setUp(self):
        u = User.objects.create_user('etu', password='pass12345', role='etudiant')
        Etudiant.objects.create(user=u, formation='L3')
        ua = User.objects.create_user('entA', password='pass12345', role='entreprise')
        self.ent_a = Entreprise.objects.create(user=ua, nom='A', secteur='IT')
        ub = User.objects.create_user('entB', password='pass12345', role='entreprise')
        Entreprise.objects.create(user=ub, nom='B', secteur='Finance')
        self.offre = Offre.objects.create(
            entreprise=self.ent_a, titre='Stage Django', description='...',
            type='stage', localisation='Dakar',
            date_limite=timezone.localdate() + timedelta(days=10))


class OffreModelTests(OffreBaseTest):
    def test_offre_ouverte(self):
        self.assertTrue(self.offre.est_ouverte())

    def test_offre_expiree_fermee(self):
        self.offre.date_limite = timezone.localdate() - timedelta(days=1)
        self.assertFalse(self.offre.est_ouverte())

    def test_cloturer(self):
        self.offre.cloturer()
        self.assertEqual(self.offre.statut, 'cloturee')
        self.assertFalse(self.offre.est_ouverte())


class OffreViewTests(OffreBaseTest):
    def test_etudiant_ne_peut_pas_creer_offre(self):
        self.client.login(username='etu', password='pass12345')
        self.assertEqual(self.client.get(reverse('offre_create')).status_code, 403)

    def test_autre_entreprise_ne_peut_pas_modifier(self):   # RG2
        self.client.login(username='entB', password='pass12345')
        reponse = self.client.get(reverse('offre_update', args=[self.offre.pk]))
        self.assertEqual(reponse.status_code, 404)

    def test_entreprise_cree_offre(self):
        self.client.login(username='entA', password='pass12345')
        self.client.post(reverse('offre_create'), {
            'titre': 'Emploi Dev', 'description': 'x', 'type': 'emploi',
            'localisation': 'Thiès',
            'date_limite': (timezone.localdate() + timedelta(days=5)).isoformat(),
        })
        self.assertTrue(Offre.objects.filter(titre='Emploi Dev', entreprise=self.ent_a).exists())

    def test_recherche_par_type(self):
        self.client.login(username='etu', password='pass12345')
        reponse = self.client.get(reverse('offre_list'), {'type': 'emploi'})
        self.assertEqual(len(reponse.context['offres']), 0)
        reponse = self.client.get(reverse('offre_list'), {'type': 'stage'})
        self.assertEqual(len(reponse.context['offres']), 1)
        
class AccueilTests(OffreBaseTest):
    def test_accueil_public_affiche_offres(self):
        reponse = self.client.get(reverse('accueil'))      # sans être connecté
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, 'Stage Django')

    def test_accueil_cache_offres_cloturees(self):
        self.offre.cloturer()
        reponse = self.client.get(reverse('accueil'))
        self.assertNotContains(reponse, 'Stage Django')
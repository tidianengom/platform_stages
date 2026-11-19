from datetime import timedelta

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User, Etudiant, Entreprise
from offers.models import Offre
from .models import Candidature


class CandidatureTests(TestCase):
    def setUp(self):
        u = User.objects.create_user('etu', password='pass12345', role='etudiant')
        self.etudiant = Etudiant.objects.create(user=u, formation='L3')
        ua = User.objects.create_user('entA', password='pass12345', role='entreprise')
        ent_a = Entreprise.objects.create(user=ua, nom='A', secteur='IT')
        ub = User.objects.create_user('entB', password='pass12345', role='entreprise')
        Entreprise.objects.create(user=ub, nom='B', secteur='Finance')
        self.offre = Offre.objects.create(
            entreprise=ent_a, titre='Stage', description='...', type='stage',
            localisation='Dakar', date_limite=timezone.localdate() + timedelta(days=10))

    def postuler(self):
        return self.client.post(reverse('postuler', args=[self.offre.pk]),
                                {'message': 'Je suis motivé'})

    def test_etudiant_peut_postuler(self):
        self.client.login(username='etu', password='pass12345')
        self.postuler()
        self.assertEqual(Candidature.objects.count(), 1)
        self.assertEqual(Candidature.objects.first().statut, 'soumise')

    def test_pas_de_double_candidature(self):                    # RG4
        self.client.login(username='etu', password='pass12345')
        self.postuler()
        self.postuler()
        self.assertEqual(Candidature.objects.count(), 1)

    def test_contrainte_unique_en_base(self):                    # RG4 (niveau base)
        Candidature.objects.create(etudiant=self.etudiant, offre=self.offre)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Candidature.objects.create(etudiant=self.etudiant, offre=self.offre)

    def test_offre_expiree_refuse_candidature(self):             # RG3
        self.offre.date_limite = timezone.localdate() - timedelta(days=1)
        self.offre.save()
        self.client.login(username='etu', password='pass12345')
        self.postuler()
        self.assertEqual(Candidature.objects.count(), 0)

    def test_entreprise_ne_peut_pas_postuler(self):              # RG3
        self.client.login(username='entA', password='pass12345')
        self.assertEqual(self.postuler().status_code, 403)

    def test_autre_entreprise_ne_peut_pas_changer_statut(self):  # RG5
        c = Candidature.objects.create(etudiant=self.etudiant, offre=self.offre)
        self.client.login(username='entB', password='pass12345')
        reponse = self.client.post(reverse('changer_statut', args=[c.pk]), {'statut': 'acceptee'})
        self.assertEqual(reponse.status_code, 404)
        c.refresh_from_db()
        self.assertEqual(c.statut, 'soumise')

    def test_entreprise_proprietaire_change_statut(self):        # RG5
        c = Candidature.objects.create(etudiant=self.etudiant, offre=self.offre)
        self.client.login(username='entA', password='pass12345')
        self.client.post(reverse('changer_statut', args=[c.pk]), {'statut': 'acceptee'})
        c.refresh_from_db()
        self.assertEqual(c.statut, 'acceptee')
from django.test import TestCase
from django.urls import reverse

from .models import User, Etudiant, Entreprise


class InscriptionTests(TestCase):
    def test_inscription_etudiant_cree_profil(self):
        self.client.post(reverse('inscription_etudiant'), {
            'username': 'aminata', 'email': 'a@test.sn',
            'first_name': 'Aminata', 'last_name': 'Diop',
            'password1': 'MotDePasse#2026', 'password2': 'MotDePasse#2026',
            'formation': 'Licence 3 Informatique', 'competences': 'Python, Django',
        })
        user = User.objects.get(username='aminata')
        self.assertEqual(user.role, 'etudiant')
        self.assertTrue(Etudiant.objects.filter(user=user).exists())

    def test_inscription_entreprise_cree_profil(self):
        self.client.post(reverse('inscription_entreprise'), {
            'username': 'acme', 'email': 'c@acme.sn',
            'password1': 'MotDePasse#2026', 'password2': 'MotDePasse#2026',
            'nom': 'ACME', 'secteur': 'Informatique',
        })
        user = User.objects.get(username='acme')
        self.assertEqual(user.role, 'entreprise')
        self.assertTrue(Entreprise.objects.filter(user=user).exists())

    def test_dashboard_protege(self):
        reponse = self.client.get(reverse('dashboard'))
        self.assertEqual(reponse.status_code, 302)       # redirigé vers la connexion
        self.assertIn('connexion', reponse.url)
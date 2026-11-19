# Plateforme de Gestion des Stages et des Offres d'Emploi

Projet de fin de module : Programmation Orientée Objet en Python et Django (L3, 2025-2026).

## Description
Application web qui met en relation étudiants, entreprises et administrateurs.
Les entreprises publient des offres, les étudiants postulent et suivent leurs candidatures.

## Fonctionnalités
- Inscription / connexion, rôles : étudiant, entreprise, administrateur
- Profils étudiant et entreprise
- Offres : création, modification, clôture, recherche multicritère, pagination
- Candidatures : dépôt, suivi du statut, prévention des doublons
- Tableaux de bord et statistiques par rôle
- Modération des offres via l'interface d'administration

## Prérequis
- Python 3.10 ou supérieur
- Git

## Installation
```bash
git clone <URL_DU_DEPOT>
cd stages_platform
python -m venv venv
# Windows : venv\Scripts\activate    |    Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Application : http://127.0.0.1:8000/ — Administration : http://127.0.0.1:8000/admin/

## Tests
```bash
python manage.py test
```

## Comptes de démonstration
| Rôle       | Identifiant | Mot de passe |
|------------|-------------|--------------|
| Admin      | admin       | (à définir)  |
| Entreprise | acme        | (à définir)  |
| Étudiant   | aminata     | (à définir)  |

## Structure
- `accounts/` : User (rôles), Etudiant, Entreprise, permissions, tableaux de bord
- `offers/` : Offre, recherche, CRUD
- `applications/` : Candidature, statuts
- `templates/` : gabarits HTML (Bootstrap)

## Règles de gestion
RG1 un seul rôle par utilisateur · RG2 une entreprise gère uniquement ses offres ·
RG3 on postule seulement à une offre ouverte · RG4 une seule candidature par offre ·
RG5 seule l'entreprise propriétaire voit et traite les candidatures · RG6 l'admin modère.

## Auteur
Groupe 6 : L3 Informatique
Cheikh Tidjane Ngom (Chef du projet)
Mame Kalla Seck
Amy Thiam
Aisatou Diao
Ndeye Diaw touré